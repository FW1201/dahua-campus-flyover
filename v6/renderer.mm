#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <simd/simd.h>
#include <cstdio>
#include <chrono>
#include <cmath>
#include <vector>
using namespace simd;
using namespace std;
using Clock=chrono::steady_clock;
struct Frame{float4x4 c;float4 info;};
struct Draw{float first,n,start,count,x,y,z,r,rig;};
static id<MTLDevice> gpu;
static id<MTLLibrary> lib;
static id<MTLBuffer> load(NSString* file){
 NSData* data=[NSData dataWithContentsOfFile:[@"work/" stringByAppendingString:file]];
 if(!data.length){NSLog(@"Missing %@",file);exit(2);}
 return [gpu newBufferWithBytes:data.bytes length:data.length options:MTLResourceStorageModeShared];
}
static id<MTLTexture> texture(MTLPixelFormat fmt,int w,int h,int samples=1,bool output=false){
 auto t=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:NO];
 t.usage=output?MTLTextureUsageShaderWrite:MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
 t.storageMode=output?MTLStorageModeShared:MTLStorageModePrivate;
 if(samples>1){t.textureType=MTLTextureType2DMultisample;t.sampleCount=samples;t.storageMode=MTLStorageModeMemoryless;t.usage=MTLTextureUsageRenderTarget;}
 auto tx=[gpu newTextureWithDescriptor:t];assert(tx);return tx;
}
static id<MTLRenderPipelineState> pipeline(NSString* vertex,NSString* fragment,int samples=1){
 auto p=[MTLRenderPipelineDescriptor new];p.vertexFunction=[lib newFunctionWithName:vertex];
 if(fragment){p.fragmentFunction=[lib newFunctionWithName:fragment];p.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;}
 p.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;p.rasterSampleCount=samples;
 NSError* err=nil;auto ps=[gpu newRenderPipelineStateWithDescriptor:p error:&err];if(!ps){NSLog(@"%@",err);exit(3);}return ps;
}
int main(int argc,char** argv){@autoreleasepool{
 if(argc<5){fprintf(stderr,"width samples start end [frames separated by space instead of range if end=0]\n");return 1;}
 int w=atoi(argv[1]),h=w*9/16,aa=atoi(argv[2]),first=atoi(argv[3]),last=atoi(argv[4]);
 auto start=Clock::now();
 gpu=MTLCreateSystemDefaultDevice();if(!gpu){fprintf(stderr,"No GPU\n");return 1;}
 NSError* err=nil;NSString* code=[NSString stringWithContentsOfFile:@"campus.metal" encoding:NSUTF8StringEncoding error:&err];
 lib=[gpu newLibraryWithSource:code options:nil error:&err];if(!lib){NSLog(@"%@",err);return 1;}
 auto scene=load(@"scene.bin"),model=load(@"model.bin"),draws=load(@"draw.bin"),motion=load(@"motion.bin"),camera=load(@"cam.bin");
 auto draw=(Draw*)draws.contents;int tot=draws.length/sizeof(Draw);
 auto cams=(float4x4*)camera.contents;
 assert(camera.length==2256*64 && motion.length%2256==0);
 auto queue=[gpu newCommandQueue];auto ds=[MTLDepthStencilDescriptor new];ds.depthCompareFunction=MTLCompareFunctionLess;ds.depthWriteEnabled=true;auto depth=[gpu newDepthStencilStateWithDescriptor:ds];
 ds.depthCompareFunction=MTLCompareFunctionGreater;auto reversed=[gpu newDepthStencilStateWithDescriptor:ds];
 auto shadowPS=pipeline(@"lightVS",nil),mainPS=pipeline(@"vs",@"fs",aa);
 auto post=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"finish"] error:&err];assert(post);
 auto sh=texture(MTLPixelFormatDepth32Float,8192,8192),mob=texture(MTLPixelFormatDepth32Float,4096,4096);
 auto z=texture(MTLPixelFormatDepth32Float,w,h),raw=texture(MTLPixelFormatRGBA16Float,w,h);
 auto zAA=aa>1?texture(MTLPixelFormatDepth32Float,w,h,aa):z;
 auto rgbAA=aa>1?texture(MTLPixelFormatRGBA16Float,w,h,aa):raw;
 id<MTLTexture> out[3];id<MTLCommandBuffer> cmds[3];
 for(int k=0;k<3;k++)out[k]=texture(MTLPixelFormatBGRA8Unorm,w,h,1,true);
 vector<unsigned char> pixels(w*h*4);
 vector<int> frames;if(last)for(int i=first;i<=last;i++)frames.push_back(i);else for(int i=5;i<argc;i++)frames.push_back(atoi(argv[i]));
 auto flush=[&](int idx){
  int k=idx%3;[cmds[k] waitUntilCompleted];if(cmds[k].error){NSLog(@"%@",cmds[k].error);exit(5);}
  [out[k] getBytes:pixels.data() bytesPerRow:w*4 fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
  if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())exit(6);
  if(idx%48==0||idx+1==frames.size())fprintf(stderr,"frame %d  %.2fs  GPU %.1fms\n",frames[idx],chrono::duration<double>(Clock::now()-start).count(),1000*(cmds[k].GPUEndTime-cmds[k].GPUStartTime));
 };
 for(int t=0;t<frames.size();t++){@autoreleasepool{
  int k=t%3,fr=frames[t];assert(fr>0&&fr<=2256);if(t>=3)flush(t-3);
  auto cb=[queue commandBuffer];cmds[k]=cb;
  Frame f={cams[fr-1],{float(w),float(h),float(fr),0}};
  for(int pass=t?1:0;pass<3;pass++){
   auto rp=[MTLRenderPassDescriptor renderPassDescriptor];auto dep=rp.depthAttachment;
   dep.texture=pass==0?sh:pass==1?mob:zAA;
   dep.loadAction=MTLLoadActionClear;dep.clearDepth=pass==2?0.:1.;dep.storeAction=MTLStoreActionStore;
   if(pass==2){
    auto color=rp.colorAttachments[0];color.texture=rgbAA;color.loadAction=MTLLoadActionClear;color.storeAction=MTLStoreActionStore;
    if(aa>1){dep.resolveTexture=z;dep.storeAction=MTLStoreActionMultisampleResolve;color.resolveTexture=raw;color.storeAction=MTLStoreActionMultisampleResolve;}
   }
   auto e=[cb renderCommandEncoderWithDescriptor:rp];
   [e setRenderPipelineState:pass==2?mainPS:shadowPS];[e setDepthStencilState:pass==2?reversed:depth];
   [e setVertexBuffer:scene offset:0 atIndex:0];[e setVertexBuffer:model offset:0 atIndex:1];[e setVertexBuffer:motion offset:(fr-1)*(motion.length/2256) atIndex:2];
   if(pass==2){
    [e setVertexBytes:&f length:sizeof(f) atIndex:3];[e setFragmentBytes:&f length:sizeof(f) atIndex:3];
    [e setFragmentTexture:sh atIndex:0];[e setFragmentTexture:mob atIndex:1];
   }
   for(int i=0;i<tot;i++){
    Draw d=draw[i];if(pass<2&&pass!=int(d.rig))continue;
    if(pass==2&&d.count==1&&!d.rig){
     auto a=((float4x4*)model.contents)[int(d.start)];
     float3 p=(a*float4{d.x,d.y,d.z,1}).xyz-f.c.columns[3].xyz;
     float zc=-dot(p,f.c.columns[2].xyz),r=d.r*std::max(1.f,length(a.columns[0].xyz))*1.5f;
     float b=18.f/f.c.columns[3].w;
     if(zc<-r||abs(dot(p,f.c.columns[0].xyz))>zc*b+r||abs(dot(p,f.c.columns[1].xyz))>zc*b*.5625f+r)continue;
    }
    [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:int(d.first) vertexCount:int(d.n) instanceCount:int(d.count) baseInstance:int(d.start)];
   }
   [e endEncoding];
  }
  auto comp=[cb computeCommandEncoder];[comp setComputePipelineState:post];[comp setTexture:raw atIndex:0];[comp setTexture:z atIndex:1];[comp setTexture:out[k] atIndex:2];[comp setBytes:&f length:sizeof(f) atIndex:0];
  [comp dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[comp endEncoding];[cb commit];
 }}
 for(int i=std::max(0,(int)frames.size()-3);i<frames.size();i++)flush(i);
}return 0;}

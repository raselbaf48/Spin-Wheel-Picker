import os,subprocess,shutil,zipfile,sys,secrets
ROOT=os.path.expanduser("~/workspace/spin-wheel-picker");AND=os.path.join(ROOT,"android");MB=os.path.join(AND,"manual-build")
JDK=os.path.expanduser("~/workspace/android-tools/jdk/bin");BT=os.path.expanduser("~/workspace/android-tools/sdk/build-tools/35.0.0")
AJ=os.path.expanduser("~/workspace/android-tools/sdk/platforms/android-35/android.jar")
def run(cmd):
    print("+"," ".join(cmd[:5]),flush=True);r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode:print(r.stdout[-3000:]);print(r.stderr[-3000:]);sys.exit(1)
    return r
# icons
from PIL import Image,ImageDraw
COLORS=["#ef476f","#ffd166","#06d6a0","#118ab2","#9b5de5","#f15bb5"]
for dpi,size in [("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)]:
    d=os.path.join(AND,f"app/src/main/res/mipmap-{dpi}");os.makedirs(d,exist_ok=True)
    img=Image.new("RGBA",(size,size),(6,35,27,255));dr=ImageDraw.Draw(img);m=size*0.06
    for i,c in enumerate(COLORS):dr.pieslice([m,m,size-m,size-m],start=i*60-90,end=(i+1)*60-90,fill=c,outline="white",width=max(1,size//64))
    r=size*0.13;dr.ellipse([size/2-r,size/2-r,size/2+r,size/2+r],fill="white",outline="#ffd166",width=max(2,size//48))
    img.save(os.path.join(d,"ic_launcher.png"));img.save(os.path.join(d,"ic_launcher_round.png"))
work=os.path.join(MB,"work")
if os.path.exists(work):shutil.rmtree(work)
os.makedirs(work)
run([os.path.join(BT,"aapt2"),"compile","--dir",os.path.join(AND,"app/src/main/res"),"-o",os.path.join(work,"res.zip")])
run([os.path.join(BT,"aapt2"),"link","-o",os.path.join(work,"base.apk"),"-I",AJ,"--manifest",os.path.join(AND,"app/src/main/AndroidManifest.xml"),"--min-sdk-version","23","--target-sdk-version","35","--version-code","2","--version-name","1.1",os.path.join(work,"res.zip")])
os.makedirs(os.path.join(work,"classes"))
src=os.path.join(AND,"app/src/main/java/baf/spinwheel/app/MainActivity.java")
run([os.path.join(JDK,"javac"),"-encoding","UTF-8","-source","17","-target","17","-cp",AJ,"-d",os.path.join(work,"classes"),src])
run([os.path.join(JDK,"jar"),"--create","--file",os.path.join(work,"app.jar"),"-C",os.path.join(work,"classes"),"."])
os.makedirs(os.path.join(work,"dex"))
run([os.path.join(BT,"d8"),"--lib",AJ,"--min-api","23","--output",os.path.join(work,"dex"),os.path.join(work,"app.jar")])
with zipfile.ZipFile(os.path.join(work,"base.apk"),"a",zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(work,"dex/classes.dex"),"classes.dex")
run([os.path.join(BT,"zipalign"),"-f","-p","4",os.path.join(work,"base.apk"),os.path.join(work,"aligned.apk")])
ks=os.path.join(MB,"spinwheel.keystore");pwf=os.path.join(MB,"keystore-password.txt")
if not os.path.exists(ks):
    pw=secrets.token_hex(16);open(pwf,"w").write(pw);os.chmod(pwf,0o600)
    run([os.path.join(JDK,"keytool"),"-genkeypair","-keystore",ks,"-alias","spinwheel","-keyalg","RSA","-keysize","2048","-validity","10000","-storepass",pw,"-keypass",pw,"-dname","CN=Spin Wheel Picker, O=BAF, C=BD"])
pw=open(pwf).read().strip()
out=os.path.join(MB,"SpinWheel.apk")
run([os.path.join(BT,"apksigner"),"sign","--ks",ks,"--ks-key-alias","spinwheel","--ks-pass",f"pass:{pw}","--key-pass",f"pass:{pw}","--out",out,os.path.join(work,"aligned.apk")])
run([os.path.join(BT,"apksigner"),"verify","--print-certs",out])
print("APK",os.path.getsize(out))

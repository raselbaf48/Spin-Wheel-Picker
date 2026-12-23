package baf.spinwheel.app;
import android.app.Activity;
import android.app.DownloadManager;
import android.content.Context;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.File;
public class MainActivity extends Activity {
    private WebView web;
    public class Bridge {
        @JavascriptInterface public int getVersionCode(){ return 2; }
        @JavascriptInterface public boolean isNativePlatform(){ return true; }
        @JavascriptInterface public void downloadAndInstall(String url){
            String full = url.startsWith("http") ? url : "https://spinwheel-picker.pages.dev" + url;
            DownloadManager dm=(DownloadManager)getSystemService(Context.DOWNLOAD_SERVICE);
            DownloadManager.Request req=new DownloadManager.Request(Uri.parse(full));
            req.setTitle("Spin Wheel Picker update");
            req.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            req.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS,"SpinWheel.apk");
            dm.enqueue(req);
        }
    }
    @Override protected void onCreate(Bundle s){
        super.onCreate(s);
        web=new WebView(this);
        WebSettings ws=web.getSettings();
        ws.setJavaScriptEnabled(true); ws.setDomStorageEnabled(true);
        web.setVerticalScrollBarEnabled(false); web.setHorizontalScrollBarEnabled(false);
        web.addJavascriptInterface(new Bridge(),"SpinWheelDownloader");
        web.setWebViewClient(new WebViewClient());
        web.setOnApplyWindowInsetsListener((v,insets)->{
            int top=insets.getSystemWindowInsetTop();
            int bottom=insets.getSystemWindowInsetBottom();
            v.setPadding(0,top,0,bottom);
            return insets;
        });
        setContentView(web);
        web.loadUrl("https://spinwheel-picker.pages.dev/");
    }
    @Override public void onBackPressed(){ if(web!=null&&web.canGoBack())web.goBack(); else super.onBackPressed(); }
}

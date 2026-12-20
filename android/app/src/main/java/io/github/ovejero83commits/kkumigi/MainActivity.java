package io.github.ovejero83commits.kkumigi;

import android.app.Activity;
import android.content.ContentResolver;
import android.content.ContentValues;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import android.window.OnBackInvokedDispatcher;

import java.io.OutputStream;

/** 꾸미기 놀이터: 게임(assets/index.html)을 인터넷 없이 띄우는 화면 하나짜리 앱. */
public class MainActivity extends Activity {

    private static final String START_URL = "file:///android_asset/index.html";

    private static final String BACK_JS =
            "(function(){"
            + "var v=document.getElementById('viewer');"
            + "if(v&&v.classList.contains('on')){document.getElementById('vClose').click();return 'ok';}"
            + "var q=document.getElementById('qrBox');"
            + "if(q&&q.classList.contains('on')){q.classList.remove('on');return 'ok';}"
            + "var b=document.querySelector('.scr.on .back');"
            + "if(b){b.click();return 'ok';}"
            + "return 'exit';})()";

    private WebView web;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(0xFF, 0xD3, 0xE4));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.addJavascriptInterface(new Bridge(), "Android");
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                // 게임 밖으로 나가는 링크는 열지 않는다 (어린이 앱).
                return !req.getUrl().toString().startsWith("file:///android_asset/");
            }
        });

        // Android 15+ 는 화면 끝까지 그리므로 상태바/내비게이션바 만큼 여백을 준다.
        web.setOnApplyWindowInsetsListener((v, insets) -> {
            int l, t, r, b;
            if (Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets i = insets.getInsets(
                        WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                l = i.left; t = i.top; r = i.right; b = i.bottom;
            } else {
                l = insets.getSystemWindowInsetLeft(); t = insets.getSystemWindowInsetTop();
                r = insets.getSystemWindowInsetRight(); b = insets.getSystemWindowInsetBottom();
            }
            v.setPadding(l, t, r, b);
            return insets;
        });

        setContentView(web);

        if (savedInstanceState != null) {
            web.restoreState(savedInstanceState);
        } else {
            web.loadUrl(START_URL);
        }

        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                    OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::handleBack);
        }
    }

    private void handleBack() {
        web.evaluateJavascript(BACK_JS, result -> {
            if (result == null || result.contains("exit")) finish();
        });
    }

    @SuppressWarnings("deprecation")
    @Override
    public void onBackPressed() {
        handleBack();
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        web.saveState(outState);
    }

    @Override
    protected void onPause() {
        super.onPause();
        web.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
    }

    /** 게임 화면에서 부르는 기능: 사진을 휴대폰 사진첩(Pictures/꾸미기 놀이터)에 저장. */
    private class Bridge {
        @JavascriptInterface
        public boolean isApp() {
            return true;
        }

        @JavascriptInterface
        public void savePhoto(String dataUrl) {
            boolean ok = false;
            try {
                int comma = dataUrl.indexOf(',');
                byte[] png = Base64.decode(dataUrl.substring(comma + 1), Base64.DEFAULT);
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.Images.Media.DISPLAY_NAME,
                        "kkumigi_" + System.currentTimeMillis() + ".png");
                cv.put(MediaStore.Images.Media.MIME_TYPE, "image/png");
                cv.put(MediaStore.Images.Media.RELATIVE_PATH,
                        Environment.DIRECTORY_PICTURES + "/꾸미기 놀이터");
                cv.put(MediaStore.Images.Media.IS_PENDING, 1);
                ContentResolver cr = getContentResolver();
                Uri uri = cr.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, cv);
                if (uri != null) {
                    try (OutputStream os = cr.openOutputStream(uri)) {
                        if (os != null) {
                            os.write(png);
                            ok = true;
                        }
                    }
                    cv.clear();
                    cv.put(MediaStore.Images.Media.IS_PENDING, 0);
                    cr.update(uri, cv, null, null);
                }
            } catch (Exception e) {
                ok = false;
            }
            final boolean done = ok;
            runOnUiThread(() -> Toast.makeText(MainActivity.this,
                    done ? "사진첩에 저장했어요!" : "저장하지 못했어요. 다시 해 볼까?",
                    Toast.LENGTH_SHORT).show());
        }
    }
}

package com.d3m0ig.cofre;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.provider.OpenableColumns;
import java.io.OutputStream;
import android.hardware.biometrics.BiometricManager;
import android.hardware.biometrics.BiometricPrompt;
import android.os.Build;
import android.os.CancellationSignal;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import androidx.core.app.NotificationManagerCompat;
import androidx.core.content.FileProvider;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.webkit.WebViewAssetLoader;

import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

/** Janela principal: mostra a app web (assets/index.html) e dá-lhe acesso a funções do Android. */
public class MainActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private static final String START_URL = "https://" + HOST + "/assets/index.html";
    private static final int FILE_REQUEST = 41;
    private static final int BACKUP_TARGET_REQUEST = 52;

    private WebView web;
    private ValueCallback<Uri[]> fileCallback;
    private String pendingAction;
    private boolean pageReady;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(0xFF0B1220);
        web = new WebView(this);
        root.addView(web, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);

        // Android 15 desenha por baixo das barras do sistema: reservar esse espaço (e o do teclado).
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets bars = insets.getInsets(WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            Insets ime = insets.getInsets(WindowInsetsCompat.Type.ime());
            v.setPadding(bars.left, bars.top, bars.right, Math.max(bars.bottom, ime.bottom));
            return WindowInsetsCompat.CONSUMED;
        });

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true);
        s.setMediaPlaybackRequiresUserGesture(true);

        final WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
                .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this))
                .build();

        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return loader.shouldInterceptRequest(request.getUrl());
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                pageReady = true;
                dispatchAction();
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri u = request.getUrl();
                if (HOST.equals(u.getHost())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (ActivityNotFoundException ignored) { }
                return true;
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = callback;
                boolean image = Arrays.asList(params.getAcceptTypes()).toString().contains("image/");
                Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType(image ? "image/*" : "*/*");
                try {
                    startActivityForResult(Intent.createChooser(i, image ? "Escolher fotografia" : "Escolher ficheiro"), FILE_REQUEST);
                } catch (ActivityNotFoundException e) {
                    fileCallback = null;
                    return false;
                }
                return true;
            }
        });

        web.addJavascriptInterface(new Bridge(), "CofreNative");
        pendingAction = getIntent() != null ? getIntent().getStringExtra("action") : null;
        if (savedInstanceState != null) web.restoreState(savedInstanceState);
        else web.loadUrl(START_URL);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        String a = intent.getStringExtra("action");
        if (a != null) { pendingAction = a; dispatchAction(); }
    }

    private void dispatchAction() {
        if (!pageReady || pendingAction == null) return;
        String a = pendingAction.replaceAll("[^A-Za-z]", "");
        pendingAction = null;
        web.evaluateJavascript("window.onNativeAction&&window.onNativeAction('" + a + "')", null);
    }

    private String displayName(Uri u) {
        try (Cursor c = getContentResolver().query(u, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (c != null && c.moveToFirst()) return c.getString(0);
        } catch (Exception ignored) { }
        return "";
    }

    private Uri backupUri() {
        String s = getSharedPreferences("ml_backup", MODE_PRIVATE).getString("uri", null);
        return s == null ? null : Uri.parse(s);
    }

    /** Guarda também uma cópia local (as 4 mais recentes) dentro da app. */
    private void keepLocalCopy(String json) {
        try {
            File dir = new File(getFilesDir(), "backups");
            if (!dir.exists() && !dir.mkdirs()) return;
            String day = new java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.ROOT).format(new java.util.Date());
            try (FileOutputStream out = new FileOutputStream(new File(dir, "myledger-" + day + ".json"))) {
                out.write(json.getBytes(StandardCharsets.UTF_8));
            }
            File[] all = dir.listFiles();
            if (all != null && all.length > 4) {
                java.util.Arrays.sort(all, (a, b) -> b.getName().compareTo(a.getName()));
                for (int i = 4; i < all.length; i++) //noinspection ResultOfMethodCallIgnored
                    all[i].delete();
            }
        } catch (Exception ignored) { }
    }

    private void js(String code) { runOnUiThread(() -> web.evaluateJavascript(code, null)); }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == BACKUP_TARGET_REQUEST) {
            boolean ok = false;
            String name = "";
            if (resultCode == RESULT_OK && data != null && data.getData() != null) {
                Uri u = data.getData();
                try {
                    getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
                } catch (Exception ignored) { }
                getSharedPreferences("ml_backup", MODE_PRIVATE).edit().putString("uri", u.toString()).apply();
                name = displayName(u);
                ok = true;
            }
            String safe = name.replace("\\", "").replace("'", "");
            js("window.onBackupTarget&&window.onBackupTarget(" + ok + ",'" + safe + "')");
            return;
        }
        if (requestCode == FILE_REQUEST && fileCallback != null) {
            Uri[] result = null;
            if (resultCode == RESULT_OK && data != null && data.getData() != null) result = new Uri[]{data.getData()};
            fileCallback.onReceiveValue(result);
            fileCallback = null;
            return;
        }
        super.onActivityResult(requestCode, resultCode, data);
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
        web.evaluateJavascript("window.onNativeResume&&window.onNativeResume()", null);
    }

    @Override
    protected void onPause() {
        web.onPause();
        super.onPause();
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        web.saveState(outState);
    }

    @Override
    public void onBackPressed() {
        web.evaluateJavascript("window.onNativeBack?window.onNativeBack():false", value -> {
            if (!"true".equals(value)) moveTaskToBack(true);
        });
    }

    /** Funções que a página pode chamar através de window.CofreNative. */
    private class Bridge {
        @JavascriptInterface
        public String version() { return BuildConfigHolder.versionName(MainActivity.this); }

        @JavascriptInterface
        public void shareFile(String name, String content, String mime) {
            try {
                File dir = new File(getCacheDir(), "share");
                if (!dir.exists() && !dir.mkdirs()) throw new Exception("pasta");
                String safe = name.replaceAll("[^A-Za-z0-9._-]", "_");
                File f = new File(dir, safe);
                try (FileOutputStream out = new FileOutputStream(f)) {
                    out.write(content.getBytes(StandardCharsets.UTF_8));
                }
                Uri uri = FileProvider.getUriForFile(MainActivity.this, "com.d3m0ig.cofre.files", f);
                Intent send = new Intent(Intent.ACTION_SEND);
                send.setType(mime);
                send.putExtra(Intent.EXTRA_STREAM, uri);
                send.putExtra(Intent.EXTRA_TITLE, safe);
                send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                runOnUiThread(() -> startActivity(Intent.createChooser(send, "Guardar ou partilhar")));
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "Não foi possível partilhar o ficheiro", Toast.LENGTH_LONG).show());
            }
        }

        @JavascriptInterface
        public void chooseBackupFile() {
            Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType("application/json");
            i.putExtra(Intent.EXTRA_TITLE, "myledger-copia-automatica.json");
            runOnUiThread(() -> {
                try { startActivityForResult(i, BACKUP_TARGET_REQUEST); }
                catch (ActivityNotFoundException e) { js("window.onBackupTarget&&window.onBackupTarget(false,'')"); }
            });
        }

        @JavascriptInterface
        public String backupTargetName() {
            Uri u = backupUri();
            return u == null ? "" : displayName(u);
        }

        @JavascriptInterface
        public void clearBackupTarget() { getSharedPreferences("ml_backup", MODE_PRIVATE).edit().remove("uri").apply(); }

        /** Reescreve o ficheiro escolhido (ex.: no Google Drive) com a cópia. Corre fora da janela principal. */
        @JavascriptInterface
        public boolean writeBackup(String json) {
            keepLocalCopy(json);
            Uri u = backupUri();
            if (u == null) return false;
            byte[] data = json.getBytes(StandardCharsets.UTF_8);
            for (String mode : new String[]{"wt", "w"}) {
                try (OutputStream out = getContentResolver().openOutputStream(u, mode)) {
                    if (out == null) continue;
                    out.write(data);
                    out.flush();
                    return true;
                } catch (Exception ignored) { }
            }
            return false;
        }

        @JavascriptInterface
        public void scheduleReminders(String json) { Reminders.schedule(MainActivity.this, json); }

        @JavascriptInterface
        public void notifyNow(String title, String text) { Reminders.show(MainActivity.this, (int) (System.currentTimeMillis() % 100000000L) + 1000, title, text); }

        @JavascriptInterface
        public boolean notificationsAllowed() { return Reminders.allowed(MainActivity.this); }

        @JavascriptInterface
        public void requestNotificationPermission() {
            if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                runOnUiThread(() -> requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 7));
            } else {
                runOnUiThread(() -> {
                    Intent i = new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName());
                    try { startActivity(i); } catch (ActivityNotFoundException ignored) { }
                });
            }
        }

        @JavascriptInterface
        public void updateWidget(String json) { LedgerWidget.save(MainActivity.this, json); LedgerWidget.refresh(MainActivity.this); }

        @JavascriptInterface
        public boolean canBiometric() {
            if (Build.VERSION.SDK_INT < 29) return false;
            BiometricManager bm = getSystemService(BiometricManager.class);
            if (bm == null) return false;
            if (Build.VERSION.SDK_INT >= 30) return bm.canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_WEAK) == BiometricManager.BIOMETRIC_SUCCESS;
            return bm.canAuthenticate() == BiometricManager.BIOMETRIC_SUCCESS;
        }

        @JavascriptInterface
        public void authenticate() {
            if (Build.VERSION.SDK_INT < 29) { js("window.onBioResult&&onBioResult(false)"); return; }
            runOnUiThread(() -> {
                try {
                    BiometricPrompt p = new BiometricPrompt.Builder(MainActivity.this)
                            .setTitle("Desbloquear My Ledger")
                            .setSubtitle("Usa a impressão digital")
                            .setNegativeButton("Usar PIN", getMainExecutor(), (d, w) -> js("window.onBioResult&&onBioResult(false)"))
                            .build();
                    p.authenticate(new CancellationSignal(), getMainExecutor(), new BiometricPrompt.AuthenticationCallback() {
                        @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult r) { js("window.onBioResult&&onBioResult(true)"); }
                        @Override public void onAuthenticationError(int code, CharSequence msg) { js("window.onBioResult&&onBioResult(false)"); }
                    });
                } catch (Exception e) { js("window.onBioResult&&onBioResult(false)"); }
            });
        }

        @JavascriptInterface
        public boolean hasNotificationAccess() {
            return NotificationManagerCompat.getEnabledListenerPackages(MainActivity.this).contains(getPackageName());
        }

        @JavascriptInterface
        public void openNotificationAccess() {
            runOnUiThread(() -> {
                try { startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)); }
                catch (ActivityNotFoundException e) { startActivity(new Intent(Settings.ACTION_SETTINGS)); }
            });
        }

        /** Notificações de pagamento guardadas desde a última leitura (JSON). */
        @JavascriptInterface
        public String getNotifications() { return NotificationStore.read(MainActivity.this); }

        /** Apaga as notificações já guardadas pela página (até ao instante indicado). */
        @JavascriptInterface
        public void clearNotifications(double upToTime) { NotificationStore.clearUpTo(MainActivity.this, (long) upToTime); }
    }
}

package bare;

import android.app.Activity;
import java.util.Collections;
import android.widget.FrameLayout;
import android.widget.Button;
import android.view.Gravity;
import android.os.Looper;
import android.os.Handler;
import android.graphics.drawable.Icon;
import android.content.pm.ShortcutManager;
import android.content.pm.ShortcutInfo;
import android.app.AlertDialog;
import android.app.Application;
import android.app.Fragment;
import android.app.KeyguardManager;
import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.ColorFilter;
import android.graphics.ImageDecoder;
import android.graphics.Paint;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;
import android.hardware.biometrics.BiometricPrompt;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Toast;
import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.util.Locale;
import org.chromium.base.CommandLine;

/** Bare: home page wallpaper, app lock and tab discarding. Long press on the home page. */
public final class Extras implements Application.ActivityLifecycleCallbacks, View.OnAttachStateChangeListener,
        View.OnLongClickListener {
    private static final String LOCK = "lock";
    private static final String SLEEP = "sleep";
    private static int started;
    private static boolean locked = true;
    private static boolean asking;

    private static SharedPreferences prefs(Context c) {
        return c.getSharedPreferences("bare_extras", Context.MODE_PRIVATE);
    }

    private static String say(String tr, String en) {
        return "tr".equals(Locale.getDefault().getLanguage()) ? tr : en;
    }

    // Fixes for upstream issues, off until switched on: key, Turkish, English.
    private static final String[][] FIXES = {
        {"dark", "Tüm siteleri koyu yap (#211, #435)", "Darken every site (#211, #435)"},
        {"autoplay", "Videolar kendiliğinden oynamasın (#123)", "Videos do not play by themselves (#123)"},
        {"lowram", "Az RAM modu (#460, #445)", "Low memory mode (#460, #445)"},
        {"raster", "Titreyen düğmeler için GPU rasterleştirme kapalı (#75)", "No GPU rasterization, for flicker (#75)"},
        {"nopull", "Çekince yenileme kapalı", "No pull to refresh"},
        {"parallel", "Parçalı hızlı indirme", "Parallel downloading"},
        {"navblack", "Gezinme çubuğu siyah (#387)", "Black navigation bar (#387)"},
        {"nofav", "Adres çubuğunda site ikonu yok (#403)", "No site icon in the address bar (#403)"},
    };
    /** Read by Icons for the address bar. */
    public static boolean hideFavicon;

    private static void fixes(final Activity a) {
        final SharedPreferences p = prefs(a);
        String[] names = new String[FIXES.length];
        final boolean[] on = new boolean[FIXES.length];
        for (int i = 0; i < FIXES.length; i++) {
            names[i] = say(FIXES[i][1], FIXES[i][2]);
            on[i] = p.getBoolean(FIXES[i][0], false);
        }
        new AlertDialog.Builder(a).setTitle(say("Düzeltmeler", "Fixes"))
                .setMultiChoiceItems(names, on, new DialogInterface.OnMultiChoiceClickListener() {
                    @Override
                    public void onClick(DialogInterface dialog, int which, boolean checked) {
                        p.edit().putBoolean(FIXES[which][0], checked).apply();
                    }
                })
                .setPositiveButton(say("Tamam (uygulamayı kapatıp aç)", "OK (restart the app)"), null)
                .show();
    }

    /** From Application.onCreate. */
    public static void install(Application app) {
        app.registerActivityLifecycleCallbacks(new Extras());
        if (!app.getPackageName().equals(Application.getProcessName())) return;   // renderers have no storage
        // The one-row toolbar of 2.3 is switched off once; the settings can bring it back.
        if (!prefs(app).getBoolean("adaptive_off", false)) {
            adaptive(app, false);
            prefs(app).edit().putBoolean("adaptive_off", true).apply();
        }
        shortcut(app);
    }

    private static SharedPreferences appPrefs(Context c) {
        return c.getSharedPreferences(c.getPackageName() + "_preferences", Context.MODE_PRIVATE);
    }

    private static void adaptive(Context c, boolean on) {
        appPrefs(c).edit().putBoolean("Bare.Appearance.AdaptiveAddressBar", on)
                .putBoolean("Bare.Appearance.MinimalLayout", false).apply();
    }

    /** Long press on the app icon: the Bare+ settings. */
    private static void shortcut(Context c) {
        try {
            Intent open = new Intent(Intent.ACTION_VIEW)
                    .setClassName(c, "org.chromium.chrome.browser.settings.SettingsActivity")
                    .putExtra("bare_plus", true);
            c.getSystemService(ShortcutManager.class).addDynamicShortcuts(Collections.singletonList(
                    new ShortcutInfo.Builder(c, "bare_plus").setShortLabel("Bare+")
                            .setIcon(Icon.createWithResource(c, c.getApplicationInfo().icon))
                            .setIntent(open).build()));
        } catch (RuntimeException e) {
            // no room for another shortcut: the button in the settings does the same
        }
    }

    // The tab strip on phones: the app is told it runs on a tablet.

    private static Boolean tablet;

    private static boolean tablet(Context c) {
        if (tablet != null) return tablet;
        try {
            SharedPreferences p = prefs(c);
            boolean on = p.getBoolean("tablet", false);
            if (on && p.getBoolean("tablet_pending", false)) {   // the last start never got going
                on = false;
                p.edit().putBoolean("tablet", false).putBoolean("tablet_pending", false).commit();
            } else if (on) {
                p.edit().putBoolean("tablet_pending", true).commit();
            }
            tablet = on;
            return on;
        } catch (RuntimeException e) {
            return false;   // a process without storage, or too early
        }
    }

    /** From DeviceFormFactor: 2 and up is a tablet. */
    public static int bucket(Context c, int bucket) {
        return tablet(c) ? 2 : bucket;
    }

    /** From the activities' configuration overrides, so that the tablet layouts are the ones loaded. */
    public static boolean configure(Context c, Configuration override) {
        if (!tablet(c)) return false;
        override.smallestScreenWidthDp = 600;
        return true;
    }

    /** From Application.onCreate: the switches and features the settings ask for. */
    public static void flags(Application app) {
        if (!app.getPackageName().equals(Application.getProcessName())) return;   // renderers have no storage
        SharedPreferences p = prefs(app);
        hideFavicon = p.getBoolean("nofav", false);
        CommandLine line = CommandLine.d;
        if (line == null) return;
        String features = "";
        if (p.getBoolean(SLEEP, true)) features += ",AndroidSwapPressureTabDiscard";
        if (p.getBoolean("dark", false)) features += ",WebContentsForceDark";
        if (p.getBoolean("parallel", false)) features += ",ParallelDownloading";
        if (!features.isEmpty()) {
            String on = line.b("enable-features");
            line.a("enable-features", on == null || on.isEmpty() ? features.substring(1) : on + features);
        }
        if (p.getBoolean("autoplay", false)) line.a("autoplay-policy", "document-user-activation-required");
        if (p.getBoolean("lowram", false)) line.a("enable-low-end-device-mode", null);
        if (p.getBoolean("raster", false)) line.a("disable-gpu-rasterization", null);
        if (p.getBoolean("nopull", false)) line.a("disable-pull-to-refresh-effect", null);
    }

    // The home page: long press for the settings, and the wallpaper behind it.

    public static void page(View page) {
        Extras e = new Extras();
        page.addOnAttachStateChangeListener(e);
        page.setOnLongClickListener(e);
    }

    @Override
    public void onViewAttachedToWindow(View page) {
        paint(page);
    }

    @Override
    public void onViewDetachedFromWindow(View page) {}

    private static File wallpaper(Context c) {
        return new File(c.getFilesDir(), "bare_wallpaper.jpg");
    }

    private static void paint(View page) {
        File file = wallpaper(page.getContext());
        Bitmap image = file.exists() ? BitmapFactory.decodeFile(file.getPath()) : null;
        if (image == null) return;
        View top = page;
        while (top.getParent() instanceof View) {
            View up = (View) top.getParent();
            String name = up.getClass().getName();
            if (!name.contains("NewTabPage") && !name.contains("NativePage")) break;
            top.setBackground(null);
            top = up;
        }
        int night = page.getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK;
        top.setBackground(new Cover(image, night == Configuration.UI_MODE_NIGHT_YES ? 0x66000000 : 0x66ffffff));
    }

    private static Activity activity(Context c) {
        while (c instanceof android.content.ContextWrapper) {
            if (c instanceof Activity) return (Activity) c;
            c = ((android.content.ContextWrapper) c).getBaseContext();
        }
        return null;
    }

    @Override
    public boolean onLongClick(View page) {
        Activity a = activity(page.getContext());
        if (a == null) return false;
        menu(a);
        return true;
    }

    private static void restart(Context c) {
        Toast.makeText(c, say("Uygulamayı son uygulamalardan kapatıp aç", "Close the app and open it again"),
                Toast.LENGTH_LONG).show();
    }

    private static void menu(final Activity a) {
        final SharedPreferences p = prefs(a);
        final String yes = say("Açık", "On");
        final String no = say("Kapalı", "Off");
        String[] items = {
            say("Duvar kağıdı seç", "Choose wallpaper"),
            say("Duvar kağıdını kaldır", "Remove wallpaper"),
            say("Uygulama kilidi: ", "App lock: ") + (p.getBoolean(LOCK, false) ? yes : no),
            say("Bellek azalınca sekmeleri uyut: ", "Sleep tabs when memory is low: ")
                    + (p.getBoolean(SLEEP, true) ? yes : no),
            say("Düzeltmeler…", "Fixes…"),
            say("Tek satır (adaptive) araç çubuğu: ", "One-row (adaptive) toolbar: ")
                    + (appPrefs(a).getBoolean("Bare.Appearance.AdaptiveAddressBar", false) ? yes : no),
            say("Üstte sekme şeridi (deneysel): ", "Tab strip on top (experimental): ")
                    + (p.getBoolean("tablet", false) ? yes : no),
        };
        new AlertDialog.Builder(a).setTitle("Bare+").setItems(items, new DialogInterface.OnClickListener() {
            @Override
            public void onClick(DialogInterface dialog, int which) {
                if (which == 0) {
                    Picker picker = new Picker();
                    a.getFragmentManager().beginTransaction().add(picker, "bare_picker").commit();
                } else if (which == 1) {
                    wallpaper(a).delete();
                    Toast.makeText(a, say("Yeni sekmede uygulanır", "Applies to a new tab"), Toast.LENGTH_SHORT).show();
                } else if (which == 2) {
                    boolean on = !p.getBoolean(LOCK, false);
                    KeyguardManager k = (KeyguardManager) a.getSystemService(Context.KEYGUARD_SERVICE);
                    if (on && !k.isDeviceSecure()) {
                        Toast.makeText(a, say("Önce telefona ekran kilidi koy", "Set a screen lock first"),
                                Toast.LENGTH_LONG).show();
                        return;
                    }
                    locked = false;
                    p.edit().putBoolean(LOCK, on).apply();
                } else if (which == 4) {
                    fixes(a);
                } else if (which == 5) {
                    adaptive(a, !appPrefs(a).getBoolean("Bare.Appearance.AdaptiveAddressBar", false));
                    restart(a);
                } else if (which == 6) {
                    p.edit().putBoolean("tablet", !p.getBoolean("tablet", false))
                            .putBoolean("tablet_pending", false).commit();
                    restart(a);
                } else {
                    p.edit().putBoolean(SLEEP, !p.getBoolean(SLEEP, true)).apply();
                    Toast.makeText(a, say("Uygulamayı kapatıp açınca geçerli", "Restart the app to apply"),
                            Toast.LENGTH_SHORT).show();
                }
            }
        }).show();
    }

    /** An invisible fragment, so that the picked image comes back without an activity of our own. */
    public static final class Picker extends Fragment {
        @Override
        public void onCreate(Bundle saved) {
            super.onCreate(saved);
            if (saved != null) return;
            startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT)
                    .addCategory(Intent.CATEGORY_OPENABLE).setType("image/*"), 1);
        }

        @Override
        public void onActivityResult(int request, int result, Intent data) {
            Activity a = getActivity();
            Uri uri = data == null ? null : data.getData();
            if (a != null && uri != null && result == Activity.RESULT_OK) {
                try (OutputStream out = new FileOutputStream(wallpaper(a))) {
                    Bitmap image = ImageDecoder.decodeBitmap(
                            ImageDecoder.createSource(a.getContentResolver(), uri),
                            (decoder, info, source) -> {
                                int w = info.getSize().getWidth();
                                int h = info.getSize().getHeight();
                                float k = Math.min(1f, 1920f / Math.max(w, h));
                                decoder.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
                                decoder.setTargetSize(Math.max(1, (int) (w * k)), Math.max(1, (int) (h * k)));
                            });
                    image.compress(Bitmap.CompressFormat.JPEG, 90, out);
                    Toast.makeText(a, say("Yeni sekme aç", "Open a new tab"), Toast.LENGTH_SHORT).show();
                } catch (Exception e) {
                    wallpaper(a).delete();
                    Toast.makeText(a, say("Resim açılamadı", "Could not open the image"), Toast.LENGTH_SHORT).show();
                }
            }
            getFragmentManager().beginTransaction().remove(this).commitAllowingStateLoss();
        }
    }

    /** The image fills the view, cropped to its shape, under a veil that keeps the text readable. */
    private static final class Cover extends Drawable {
        private final Bitmap image;
        private final int veil;
        private final Paint paint = new Paint(Paint.FILTER_BITMAP_FLAG);

        Cover(Bitmap image, int veil) {
            this.image = image;
            this.veil = veil;
        }

        @Override
        public void draw(Canvas canvas) {
            Rect to = getBounds();
            if (to.isEmpty()) return;
            float k = Math.max((float) to.width() / image.getWidth(), (float) to.height() / image.getHeight());
            int w = (int) (to.width() / k);
            int h = (int) (to.height() / k);
            int x = (image.getWidth() - w) / 2;
            int y = (image.getHeight() - h) / 2;
            canvas.drawBitmap(image, new Rect(x, y, x + w, y + h), to, paint);
            Paint over = new Paint();
            over.setColor(veil);
            canvas.drawRect(to, over);
        }

        @Override
        public void setAlpha(int alpha) {}

        @Override
        public void setColorFilter(ColorFilter filter) {}

        @Override
        public int getOpacity() {
            return PixelFormat.OPAQUE;
        }
    }

    // The app lock: a black cover until the fingerprint or screen lock is given.

    private static void cover(Activity a, boolean on) {
        ViewGroup decor = (ViewGroup) a.getWindow().getDecorView();
        View old = decor.findViewWithTag("bare_cover");
        if (on && old == null) {
            View black = new View(a);
            black.setTag("bare_cover");
            black.setBackgroundColor(Color.BLACK);
            black.setClickable(true);
            black.setElevation(1000f);
            decor.addView(black, new ViewGroup.LayoutParams(-1, -1));
        } else if (!on && old != null) {
            decor.removeView(old);
        }
    }

    @Override
    public void onActivityResumed(final Activity a) {
        final SharedPreferences own = prefs(a);
        if (own.getBoolean("tablet_pending", false)) {
            new Handler(Looper.getMainLooper()).postDelayed(
                    () -> own.edit().putBoolean("tablet_pending", false).apply(), 6000);
        }
        if (a.getClass().getName().endsWith(".SettingsActivity")) {
            button(a);
            if (a.getIntent().getBooleanExtra("bare_plus", false)) {
                a.getIntent().removeExtra("bare_plus");
                menu(a);
            }
        }
        if (prefs(a).getBoolean("navblack", false)) a.getWindow().setNavigationBarColor(Color.BLACK);
        boolean on = prefs(a).getBoolean(LOCK, false);
        if (Build.VERSION.SDK_INT >= 33) a.setRecentsScreenshotEnabled(!on);
        KeyguardManager k = (KeyguardManager) a.getSystemService(Context.KEYGUARD_SERVICE);
        if (!on || !locked || !k.isDeviceSecure()) {
            cover(a, false);
            return;
        }
        cover(a, true);
        if (asking) return;
        asking = true;
        new BiometricPrompt.Builder(a).setTitle("Bare").setDeviceCredentialAllowed(true).build()
                .authenticate(new CancellationSignal(), a.getMainExecutor(),
                        new BiometricPrompt.AuthenticationCallback() {
                            @Override
                            public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult result) {
                                asking = false;
                                locked = false;
                                cover(a, false);
                            }

                            @Override
                            public void onAuthenticationError(int code, CharSequence text) {
                                asking = false;
                                a.moveTaskToBack(true);
                            }
                        });
    }

    private static void button(final Activity a) {
        ViewGroup content = a.findViewById(android.R.id.content);
        if (content == null || content.findViewWithTag("bare_plus") != null) return;
        Button b = new Button(a);
        b.setTag("bare_plus");
        b.setText("Bare+");
        b.setOnClickListener(v -> menu(a));
        FrameLayout.LayoutParams at = new FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM | Gravity.END);
        int m = Math.round(16 * a.getResources().getDisplayMetrics().density);
        at.setMargins(m, m, m, 4 * m);
        content.addView(b, at);
    }

    @Override
    public void onActivityStarted(Activity a) {
        started++;
    }

    @Override
    public void onActivityStopped(Activity a) {
        if (--started <= 0 && !a.isChangingConfigurations()) {
            started = 0;
            locked = true;
            if (prefs(a).getBoolean(LOCK, false)) cover(a, true);
        }
    }

    @Override
    public void onActivityCreated(Activity a, Bundle saved) {}

    @Override
    public void onActivityPaused(Activity a) {}

    @Override
    public void onActivitySaveInstanceState(Activity a, Bundle out) {}

    @Override
    public void onActivityDestroyed(Activity a) {}
}

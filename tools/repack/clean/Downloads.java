package bare;

import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.res.Configuration;
import android.database.Cursor;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.pdf.PdfRenderer;
import android.media.MediaMetadataRetriever;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.os.ParcelFileDescriptor;
import android.util.LruCache;
import android.widget.ImageView;
import java.io.File;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Bare: a download row's picture. An APK shows its own icon, an image, video or PDF a preview,
 * anything else its extension. Drawn over Chromium's coloured file box.
 */
public final class Downloads extends Drawable {
    private static final LruCache<String, Bitmap> CACHE = new LruCache<String, Bitmap>(4 << 20) {
        @Override
        protected int sizeOf(String key, Bitmap b) {
            return b.getByteCount();
        }
    };
    private static final ExecutorService LOADER = Executors.newSingleThreadExecutor();
    private static final Set<String> UNREADABLE = ConcurrentHashMap.newKeySet();
    private static final int SIZE = 144;

    private final String label;
    private final boolean night;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
    private Bitmap picture;
    private boolean whole; // an app icon is shown as it is, a preview fills the box

    private Downloads(String label, boolean night) {
        this.label = label;
        this.night = night;
    }

    /** From the download rows, each time one is bound. */
    public static void icon(ImageView view, final String path, String name) {
        final Context context = view.getContext().getApplicationContext();
        String ext = extension(name);
        if (ext.isEmpty()) ext = extension(path);
        boolean night = (view.getResources().getConfiguration().uiMode
                & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        final Downloads d = new Downloads(ext.isEmpty() || ext.length() > 4 ? "FILE" : ext.toUpperCase(java.util.Locale.ROOT), night);
        d.whole = ext.equals("apk");
        view.setForeground(d);
        if (path == null || path.isEmpty()) return;
        final String kind = ext;
        d.picture = CACHE.get(path);
        if (d.picture != null || UNREADABLE.contains(path)) return;
        LOADER.execute(() -> {
            final Bitmap b;
            try {
                b = load(context, path, kind);
            } catch (Throwable e) {
                UNREADABLE.add(path); // the extension stays
                return;
            }
            if (b == null) {
                UNREADABLE.add(path);
                return;
            }
            CACHE.put(path, b);
            new Handler(Looper.getMainLooper()).post(() -> {
                d.picture = b;
                d.invalidateSelf();
            });
        });
    }

    private static String extension(String name) {
        if (name == null) return "";
        int dot = name.lastIndexOf('.');
        if (dot < 0 || name.indexOf('/', dot) >= 0) return "";
        return name.substring(dot + 1).toLowerCase(java.util.Locale.ROOT);
    }

    private static ParcelFileDescriptor open(Context c, String path) throws Exception {
        if (path.startsWith("content://")) return c.getContentResolver().openFileDescriptor(Uri.parse(path), "r");
        return ParcelFileDescriptor.open(new File(path), ParcelFileDescriptor.MODE_READ_ONLY);
    }

    private static Bitmap load(Context c, String path, String ext) throws Exception {
        switch (ext) {
            case "apk":
                return app(c, path);
            case "png": case "jpg": case "jpeg": case "gif": case "webp": case "bmp": case "heic": case "avif":
                return image(c, path);
            case "mp4": case "mkv": case "webm": case "mov": case "m4v": case "3gp":
                try (ParcelFileDescriptor f = open(c, path)) {
                    MediaMetadataRetriever r = new MediaMetadataRetriever();
                    try {
                        r.setDataSource(f.getFileDescriptor());
                        Bitmap frame = r.getFrameAtTime();
                        return frame == null ? null : small(frame);
                    } finally {
                        r.release();
                    }
                }
            case "pdf":
                try (PdfRenderer pdf = new PdfRenderer(open(c, path));
                        PdfRenderer.Page page = pdf.openPage(0)) {
                    Bitmap b = Bitmap.createBitmap(SIZE, Math.max(1, SIZE * page.getHeight() / page.getWidth()),
                            Bitmap.Config.ARGB_8888);
                    b.eraseColor(0xffffffff);
                    page.render(b, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY);
                    return b;
                }
            default:
                return null;
        }
    }

    private static Bitmap image(Context c, String path) throws Exception {
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inJustDecodeBounds = true;
        try (ParcelFileDescriptor f = open(c, path)) {
            BitmapFactory.decodeFileDescriptor(f.getFileDescriptor(), null, o);
        }
        o.inSampleSize = Math.max(1, Math.min(o.outWidth, o.outHeight) / SIZE);
        o.inJustDecodeBounds = false;
        try (ParcelFileDescriptor f = open(c, path)) {
            return BitmapFactory.decodeFileDescriptor(f.getFileDescriptor(), null, o);
        }
    }

    private static Bitmap small(Bitmap b) {
        float scale = (float) SIZE / Math.min(b.getWidth(), b.getHeight());
        if (scale >= 1) return b;
        return Bitmap.createScaledBitmap(b, Math.round(b.getWidth() * scale), Math.round(b.getHeight() * scale), true);
    }

    private static Bitmap app(Context c, String path) throws Exception {
        String file = path;
        ParcelFileDescriptor open = null;
        try {
            if (path.startsWith("content://")) {
                file = null;
                try (Cursor q = c.getContentResolver().query(Uri.parse(path), new String[] {"_data"}, null, null, null)) {
                    if (q != null && q.moveToFirst()) file = q.getString(0);
                } catch (RuntimeException ignored) {
                }
                if (file == null || !new File(file).canRead()) {
                    open = open(c, path);
                    file = "/proc/self/fd/" + open.getFd();
                }
            }
            PackageManager pm = c.getPackageManager();
            PackageInfo info = pm.getPackageArchiveInfo(file, 0);
            if (info == null || info.applicationInfo == null) return null;
            ApplicationInfo application = info.applicationInfo;
            application.sourceDir = file;
            application.publicSourceDir = file;
            Drawable icon = application.loadIcon(pm);
            Bitmap b = Bitmap.createBitmap(SIZE, SIZE, Bitmap.Config.ARGB_8888);
            icon.setBounds(0, 0, SIZE, SIZE);
            icon.draw(new Canvas(b));
            return b;
        } finally {
            if (open != null) open.close();
        }
    }

    @Override
    public void draw(Canvas canvas) {
        Rect r = getBounds();
        float side = Math.min(r.width(), r.height());
        RectF box = new RectF(r.exactCenterX() - side / 2, r.exactCenterY() - side / 2,
                r.exactCenterX() + side / 2, r.exactCenterY() + side / 2);
        float corner = side * .2f;
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(night ? 0xff000000 : 0xffffffff);
        canvas.drawRect(r, paint);
        if (picture != null) {
            canvas.save();
            if (!whole) {
                Path clip = new Path();
                clip.addRoundRect(box, corner, corner, Path.Direction.CW);
                canvas.clipPath(clip);
            }
            float scale = side / Math.min(picture.getWidth(), picture.getHeight());
            float w = picture.getWidth() * scale, h = picture.getHeight() * scale;
            canvas.drawBitmap(picture, null, new RectF(box.centerX() - w / 2, box.centerY() - h / 2,
                    box.centerX() + w / 2, box.centerY() + h / 2), paint);
            canvas.restore();
            return;
        }
        int ink = night ? 0xffffffff : 0xff000000;
        paint.setColor(ink);
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(side * .035f);
        box.inset(side * .02f, side * .02f);
        canvas.drawRoundRect(box, corner, corner, paint);
        paint.setStyle(Paint.Style.FILL);
        paint.setTypeface(Typeface.DEFAULT_BOLD);
        paint.setTextAlign(Paint.Align.CENTER);
        paint.setTextSize(side * (label.length() > 3 ? .24f : .29f));
        canvas.drawText(label, box.centerX(), box.centerY() - (paint.ascent() + paint.descent()) / 2, paint);
    }

    @Override
    public void setAlpha(int alpha) {
    }

    @Override
    public void setColorFilter(ColorFilter filter) {
    }

    @Override
    public int getOpacity() {
        return PixelFormat.TRANSLUCENT;
    }
}

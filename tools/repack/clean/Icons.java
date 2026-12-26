package bare;

import android.content.res.Configuration;
import android.content.res.Resources;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.ColorFilter;
import android.graphics.PixelFormat;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffColorFilter;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.VectorDrawable;

/** Bare: the site icons are a bare glyph, white on dark surfaces and black on light ones. */
public final class Icons {
    /** Whether the address bar was last drawn dark. Set each time it is drawn. */
    public static boolean dark = true;

    private static boolean night() {
        int mode = Resources.getSystem().getConfiguration().uiMode;
        return (mode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
    }

    /** The disc behind the favicons of the tab group strip. */
    public static int disc() {
        return night() ? Color.BLACK : Color.WHITE;
    }

    /** A white glyph, made black for the light theme. */
    public static Bitmap themed(Bitmap white) {
        if (white == null || night()) return white;
        Bitmap black = Bitmap.createBitmap(white.getWidth(), white.getHeight(), Bitmap.Config.ARGB_8888);
        android.graphics.Paint paint = new android.graphics.Paint();
        paint.setColorFilter(new PorterDuffColorFilter(Color.BLACK, PorterDuff.Mode.SRC_IN));
        new Canvas(black).drawBitmap(white, 0, 0, paint);
        return black;
    }

    /** In the address bar, whose colour follows the site: a glyph takes the colour that shows. */
    public static Drawable adapt(Drawable icon) {
        if (Extras.hideFavicon && icon instanceof android.graphics.drawable.BitmapDrawable) {
            return new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT);
        }
        return icon != null && !(icon instanceof VectorDrawable) && glyph(icon) ? new Glyph(icon) : icon;
    }

    private static boolean glyph(Drawable icon) {
        int n = 32;
        Bitmap small = Bitmap.createBitmap(n, n, Bitmap.Config.ARGB_8888);
        Rect before = icon.copyBounds();
        icon.setBounds(0, 0, n, n);
        icon.draw(new Canvas(small));
        icon.setBounds(before);
        int clear = 0;
        int white = 0;
        int black = 0;
        for (int y = 0; y < n; y++) {
            for (int x = 0; x < n; x++) {
                int p = small.getPixel(x, y);
                if (Color.alpha(p) < 160) {
                    clear++;
                } else if (Color.red(p) > 235 && Color.green(p) > 235 && Color.blue(p) > 235) {
                    white++;
                } else if (Color.red(p) < 20 && Color.green(p) < 20 && Color.blue(p) < 20) {
                    black++;
                } else {
                    return false;
                }
            }
        }
        return clear > n * n / 4 && (white == 0 || black == 0) && white + black > 0;
    }

    private static final class Glyph extends Drawable {
        private final Drawable icon;

        Glyph(Drawable icon) {
            this.icon = icon;
        }

        @Override
        public void draw(Canvas canvas) {
            icon.setBounds(getBounds());
            icon.setColorFilter(new PorterDuffColorFilter(dark ? Color.WHITE : Color.BLACK, PorterDuff.Mode.SRC_IN));
            icon.draw(canvas);
        }

        @Override
        public int getIntrinsicWidth() {
            return icon.getIntrinsicWidth();
        }

        @Override
        public int getIntrinsicHeight() {
            return icon.getIntrinsicHeight();
        }

        @Override
        public void setAlpha(int alpha) {
            icon.setAlpha(alpha);
        }

        @Override
        public void setColorFilter(ColorFilter filter) {}

        @Override
        public int getOpacity() {
            return PixelFormat.TRANSLUCENT;
        }
    }
}

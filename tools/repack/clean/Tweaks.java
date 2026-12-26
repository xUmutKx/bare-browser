package bare;

import android.graphics.PorterDuff;
import android.graphics.drawable.Drawable;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewTreeObserver;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.TextView;

/** Bare: small layout fixes, applied just before a view is drawn. */
public final class Tweaks implements View.OnAttachStateChangeListener, ViewTreeObserver.OnPreDrawListener {
    // resource ids of 2.3.0
    private static final int URL_BAR = 0x7f010ef6;
    private static final int TOOLBAR_BUTTONS = 0x7f010e7c;
    private static final int TAB_FAVICON = 0x7f010d79;
    private static final int TAB_TITLE = 0x7f010de4;

    private final View view;
    private final boolean card;
    private Drawable seen;
    private boolean glyph;

    private Tweaks(View view, boolean card) {
        this.view = view;
        this.card = card;
        view.addOnAttachStateChangeListener(this);
    }

    /** From ToolbarPhone.onFinishInflate. */
    public static void toolbar(View toolbar) {
        new Tweaks(toolbar, false);
    }

    /** From TabGridView.onFinishInflate. */
    public static void card(View card) {
        new Tweaks(card, true);
    }

    @Override
    public void onViewAttachedToWindow(View v) {
        v.getViewTreeObserver().addOnPreDrawListener(this);
    }

    @Override
    public void onViewDetachedFromWindow(View v) {
        v.getViewTreeObserver().removeOnPreDrawListener(this);
    }

    @Override
    public boolean onPreDraw() {
        if (card) {
            favicon();
        } else {
            corner(search());
        }
        return true;
    }

    /** A bare glyph takes the colour of the card's title: black on the white, selected card. */
    private void favicon() {
        View icon = view.findViewById(TAB_FAVICON);
        View title = view.findViewById(TAB_TITLE);
        if (!(icon instanceof ImageView) || !(title instanceof TextView)) return;
        ImageView image = (ImageView) icon;
        Drawable d = image.getDrawable();
        if (d != seen) {
            boolean had = glyph;
            seen = d;
            glyph = d != null && Icons.glyph(d);
            if (had && !glyph) image.clearColorFilter();
        }
        if (glyph) image.setColorFilter(((TextView) title).getCurrentTextColor() | 0xff000000, PorterDuff.Mode.SRC_IN);
    }

    /** The empty address bar's "Search" sits in the middle of the screen. */
    private boolean search() {
        View bar = view.findViewById(URL_BAR);
        if (!(bar instanceof EditText)) return false;
        EditText url = (EditText) bar;
        CharSequence hint = url.getHint();
        float shift = 0;
        boolean home = !url.hasFocus() && url.length() == 0 && hint != null;
        if (home) {
            int[] at = new int[2];
            url.getLocationInWindow(at);
            float left = at[0] - url.getTranslationX() + url.getPaddingLeft();
            float width = url.getPaint().measureText(hint.toString());
            shift = Math.max(0, (view.getRootView().getWidth() - width) / 2 - left);
        }
        if (Math.abs(url.getTranslationX() - shift) > 0.5f) url.setTranslationX(shift);
        return home;
    }

    /**
     * On the home screen the menu's place is empty, so the buttons move to the corner. Elsewhere
     * that place holds the share button.
     */
    private void corner(boolean home) {
        View buttons = view.findViewById(TOOLBAR_BUTTONS);
        if (buttons == null || buttons.getWidth() == 0) return;
        int right = rightmost(buttons, 0);
        float gap = 0;
        if (home && right > 0) {
            float margin = 4 * view.getResources().getDisplayMetrics().density;
            gap = Math.max(0, view.getWidth() - (buttons.getLeft() + right) - margin);
        }
        if (Math.abs(buttons.getTranslationX() - gap) > 0.5f) buttons.setTranslationX(gap);
    }

    /** Where the last button that shows ends, from the left edge of the given view. */
    private static int rightmost(View v, int left) {
        if (v.getVisibility() != View.VISIBLE || v.getWidth() == 0 || v.getAlpha() == 0) return 0;
        if (v instanceof ImageView) return left + v.getWidth();
        if (!(v instanceof ViewGroup)) return 0;
        ViewGroup group = (ViewGroup) v;
        int most = 0;
        for (int i = 0; i < group.getChildCount(); i++) {
            View child = group.getChildAt(i);
            most = Math.max(most, rightmost(child, left + child.getLeft()));
        }
        return most;
    }
}

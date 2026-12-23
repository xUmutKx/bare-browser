package android.content;
public class Intent {
    // not a compile-time constant, so that nothing from this stub is copied into the class
    public static final String EXTRA_TEXT = String.valueOf("android.intent.extra.TEXT");
    public Intent putExtra(String k, String v) { return this; }
    public Intent putExtra(String k, CharSequence v) { return this; }
}

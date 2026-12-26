package bare;

import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import java.io.PrintWriter;
import java.io.StringWriter;

/** Bare: when the app crashes, the reason is left on the clipboard, so it can be pasted into a report. */
public final class Crash implements Thread.UncaughtExceptionHandler {
    private final Context context;
    private final Thread.UncaughtExceptionHandler next;

    private Crash(Context context, Thread.UncaughtExceptionHandler next) {
        this.context = context;
        this.next = next;
    }

    public static void install(Context context) {
        Thread.UncaughtExceptionHandler now = Thread.getDefaultUncaughtExceptionHandler();
        if (context == null || now instanceof Crash) return;
        Thread.setDefaultUncaughtExceptionHandler(new Crash(context.getApplicationContext(), now));
    }

    @Override
    public void uncaughtException(Thread thread, Throwable error) {
        try {
            StringWriter text = new StringWriter();
            error.printStackTrace(new PrintWriter(text));
            String s = text.toString();
            ClipboardManager clipboard = (ClipboardManager) context.getSystemService("clipboard");
            clipboard.setPrimaryClip(ClipData.newPlainText("Bare", s.substring(0, Math.min(6000, s.length()))));
        } catch (Throwable ignored) {
            // the crash is reported as usual below
        }
        if (next != null) next.uncaughtException(thread, error);
    }
}

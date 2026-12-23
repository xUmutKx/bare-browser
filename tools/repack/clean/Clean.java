package bare;

import android.content.ClipData;
import android.content.Intent;

/** Drops tracking parameters from a link that is being copied or shared. */
public final class Clean {
    // Trackers that mean the same thing on every site; names starting with utm_ go too.
    private static final String ALL = ",fbclid,gclid,gclsrc,dclid,gbraid,wbraid,msclkid,yclid,twclid,ttclid,"
            + "li_fat_id,mc_cid,mc_eid,igshid,igsh,_ga,_gl,_hsenc,_hsmi,mkt_tok,vero_id,oly_anon_id,"
            + "oly_enc_id,__s,srsltid,";

    public static String link(String s) {
        String t = s.trim();
        if (!t.regionMatches(true, 0, "http://", 0, 7) && !t.regionMatches(true, 0, "https://", 0, 8)) return s;
        for (int i = 0; i < t.length(); i++) if (Character.isWhitespace(t.charAt(i))) return s;
        int hash = t.indexOf('#');
        String end = hash < 0 ? "" : t.substring(hash);
        String head = hash < 0 ? t : t.substring(0, hash);
        int q = head.indexOf('?');
        if (q < 0) return s;
        String drop = ALL + extra(host(head.substring(0, q)));
        StringBuilder kept = new StringBuilder();
        boolean changed = false;
        for (String p : head.substring(q + 1).split("&")) {
            int eq = p.indexOf('=');
            String name = eq < 0 ? p : p.substring(0, eq);
            if (name.startsWith("utm_") || drop.contains("," + name + ",")) {
                changed = true;
            } else if (p.length() > 0) {
                kept.append(kept.length() == 0 ? "?" : "&").append(p);
            }
        }
        return changed ? head.substring(0, q) + kept + end : s;
    }

    private static String host(String base) {
        int a = base.indexOf("//") + 2;
        int b = base.indexOf('/', a);
        String h = base.substring(a, b < 0 ? base.length() : b);
        h = h.substring(h.lastIndexOf('@') + 1);
        int port = h.indexOf(':');
        return "." + (port < 0 ? h : h.substring(0, port)).toLowerCase(java.util.Locale.ROOT);
    }

    // Short names that are trackers only on these sites and mean something elsewhere.
    private static String extra(String h) {
        if (h.endsWith(".youtube.com") || h.endsWith(".youtu.be")) return "si,feature,pp,";
        if (h.endsWith(".spotify.com")) return "si,";
        if (h.endsWith(".x.com") || h.endsWith(".twitter.com")) return "s,t,ref_src,ref_url,";
        if (h.endsWith(".reddit.com")) return "share_id,rdt,";
        if (h.contains(".google.")) {
            return "ved,ei,sxsrf,sca_esv,sca_upv,sclient,gs_lp,gs_lcrp,iflsig,uact,oq,aqs,";
        }
        return "";
    }

    public static CharSequence text(CharSequence c) {
        if (c == null) return null;
        try {
            String s = c.toString();
            String t = link(s);
            return t.equals(s) ? c : t;
        } catch (RuntimeException e) {
            return c;
        }
    }

    public static ClipData plain(CharSequence label, CharSequence text) {
        return ClipData.newPlainText(label, text(text));
    }

    public static ClipData html(CharSequence label, CharSequence text, String html) {
        CharSequence c = text(text);
        // the HTML form would still carry the old link
        return c == text ? ClipData.newHtmlText(label, text, html) : ClipData.newPlainText(label, c);
    }

    public static Intent extra(Intent i, String key, String value) {
        if (Intent.EXTRA_TEXT.equals(key) && value != null) value = text(value).toString();
        return i.putExtra(key, value);
    }

    public static Intent extra(Intent i, String key, CharSequence value) {
        if (Intent.EXTRA_TEXT.equals(key)) value = text(value);
        return i.putExtra(key, value);
    }
}

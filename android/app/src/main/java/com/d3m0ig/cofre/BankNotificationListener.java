package com.d3m0ig.cofre;

import android.app.Notification;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

import java.util.Locale;
import java.util.regex.Pattern;

/**
 * Lê as notificações de apps de bancos e pagamentos (só depois de o utilizador dar acesso
 * nas definições do Android). Guarda apenas as que têm um valor em dinheiro; tudo fica no
 * telemóvel e é interpretado pela app (index.html).
 */
public class BankNotificationListener extends NotificationListenerService {

    /** Partes do nome dos pacotes aceites (Revolut, Google Wallet, Novo Banco, MB Way, outros bancos). */
    static final String[] PACKAGE_HINTS = {
            "revolut", "walletnfcrel", "novobanco", "nbapp", "mbway", "sibs", "bank", "banco",
            "paypal", "cgd", "millennium", "santander", "bpi", "activobank", "moey", "n26",
            "bunq", "rabobank", "transferwise", "monzo", "curve"
    };

    private static final Pattern AMOUNT = Pattern.compile("\\d+[.,]\\d{2}");

    static boolean accepted(String pkg) {
        String p = pkg.toLowerCase(Locale.ROOT);
        if (p.equals("com.d3m0ig.cofre")) return false;
        for (String h : PACKAGE_HINTS) if (p.contains(h)) return true;
        return false;
    }

    @Override
    public void onNotificationPosted(StatusBarNotification sbn) {
        try {
            String pkg = sbn.getPackageName();
            if (!accepted(pkg)) return;
            Notification n = sbn.getNotification();
            if ((n.flags & Notification.FLAG_GROUP_SUMMARY) != 0) return;
            Bundle e = n.extras;
            CharSequence title = e.getCharSequence(Notification.EXTRA_TITLE);
            CharSequence text = e.getCharSequence(Notification.EXTRA_TEXT);
            CharSequence big = e.getCharSequence(Notification.EXTRA_BIG_TEXT);
            String t = title == null ? "" : title.toString();
            String b = big != null ? big.toString() : (text == null ? "" : text.toString());
            if (!AMOUNT.matcher(t + " " + b).find()) return;
            NotificationStore.add(this, pkg, t, b, sbn.getPostTime(), sbn.getKey());
        } catch (Exception ignored) {
            // nunca deixar o serviço falhar por causa de uma notificação estranha
        }
    }
}

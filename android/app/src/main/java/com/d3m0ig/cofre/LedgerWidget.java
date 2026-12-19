package com.d3m0ig.cofre;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONObject;

/** Widget do ecrã principal: disponível, gasto do mês, património e botão para novo movimento. */
public class LedgerWidget extends AppWidgetProvider {
    private static final String PREFS = "ml_widget";

    static void save(Context c, String json) {
        c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString("data", json).apply();
    }

    static void refresh(Context c) {
        try {
            AppWidgetManager m = AppWidgetManager.getInstance(c);
            ComponentName cn = new ComponentName(c, LedgerWidget.class);
            if (m.getAppWidgetIds(cn).length == 0) return;
            m.updateAppWidget(cn, views(c));
        } catch (Exception ignored) { }
    }

    private static RemoteViews views(Context c) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_ledger);
        try {
            JSONObject o = new JSONObject(c.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString("data", "{}"));
            v.setTextViewText(R.id.w_avail, o.optString("available", "—"));
            v.setTextViewText(R.id.w_month, o.optString("month", "—"));
            String worth = o.optString("worth", "");
            v.setTextViewText(R.id.w_worth, worth);
            v.setViewVisibility(R.id.w_worth_row, worth.isEmpty() ? View.GONE : View.VISIBLE);
            v.setTextViewText(R.id.w_updated, o.optString("updated", ""));
        } catch (Exception ignored) { }
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        v.setOnClickPendingIntent(R.id.w_root, PendingIntent.getActivity(c, 10, open, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT));
        Intent add = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP).putExtra("action", "newTx");
        v.setOnClickPendingIntent(R.id.w_add, PendingIntent.getActivity(c, 11, add, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT));
        return v;
    }

    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, views(c));
    }
}

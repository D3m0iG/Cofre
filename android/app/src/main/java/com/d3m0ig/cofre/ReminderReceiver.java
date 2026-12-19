package com.d3m0ig.cofre;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Mostra um lembrete agendado (só recebe intenções da própria app). */
public class ReminderReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        String title = i.getStringExtra("title");
        if (title == null) return;
        Reminders.show(c, i.getIntExtra("id", 1), title, i.getStringExtra("text") == null ? "" : i.getStringExtra("text"));
    }
}

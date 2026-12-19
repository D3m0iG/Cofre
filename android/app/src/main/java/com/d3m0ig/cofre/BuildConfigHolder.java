package com.d3m0ig.cofre;

import android.content.Context;

/** Lê a versão instalada sem depender da classe BuildConfig gerada. */
final class BuildConfigHolder {
    private BuildConfigHolder() { }

    static String versionName(Context c) {
        try {
            return c.getPackageManager().getPackageInfo(c.getPackageName(), 0).versionName;
        } catch (Exception e) {
            return "?";
        }
    }
}

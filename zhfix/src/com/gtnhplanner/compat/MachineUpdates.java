package com.gtnhplanner.compat;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

/**
 * Compatibility bridge for the GT5-Unofficial machine-update thread switch.
 *
 * <p>GTNH 2.9.0 - 2.9.2 (GT5U &lt;= 5.09.54.277) exposes static methods on
 * {@code gregtech.api.threads.RunnableMachineUpdate}: {@code isCurrentThreadEnabled()} and
 * {@code setCurrentThreadEnabled(boolean)}.</p>
 *
 * <p>GTNH 2.9.3 (GT5U 5.09.54.279) moved them to the per-thread update manager:
 * {@code GTMod.proxy.getRunnableUpdateManager().isCurrentThreadEnabled()} /
 * {@code setCurrentThreadEnabled(boolean)}.</p>
 *
 * <p>The class is compiled without any GT5U compile-time dependency and resolves the
 * available API lazily at runtime, so the same jar keeps working on both pack versions.</p>
 */
public final class MachineUpdates {

    private static Object manager;
    private static Method managerIsEnabled;
    private static Method managerSetEnabled;
    private static Method legacyIsEnabled;
    private static Method legacySetEnabled;
    private static boolean resolved;

    private MachineUpdates() {}

    private static synchronized void resolve() {
        if (resolved) {
            return;
        }
        resolved = true;
        try {
            Class<?> gtMod = Class.forName("gregtech.GTMod");
            Field proxyField = gtMod.getField("proxy");
            Object proxy = proxyField.get(null);
            if (proxy != null) {
                Method getManager = proxy.getClass().getMethod("getRunnableUpdateManager");
                Object mgr = getManager.invoke(proxy);
                if (mgr != null) {
                    Method isEnabled = mgr.getClass().getMethod("isCurrentThreadEnabled");
                    Method setEnabled = mgr.getClass().getMethod("setCurrentThreadEnabled", boolean.class);
                    manager = mgr;
                    managerIsEnabled = isEnabled;
                    managerSetEnabled = setEnabled;
                    return;
                }
            }
        } catch (Throwable ignored) {
            // GTNH 2.9.0 - 2.9.2: no per-thread update manager yet, fall through to the legacy API.
        }
        try {
            Class<?> legacy = Class.forName("gregtech.api.threads.RunnableMachineUpdate");
            Method isEnabled = legacy.getMethod("isCurrentThreadEnabled");
            Method setEnabled = legacy.getMethod("setCurrentThreadEnabled", boolean.class);
            legacyIsEnabled = isEnabled;
            legacySetEnabled = setEnabled;
        } catch (Throwable ignored) {
            // Neither API is present (unsupported GT5U build): calls become harmless no-ops.
        }
    }

    /** @return whether machine block updates are enabled on the current thread. */
    public static boolean isCurrentThreadEnabled() {
        resolve();
        try {
            if (managerIsEnabled != null) {
                return ((Boolean) managerIsEnabled.invoke(manager)).booleanValue();
            }
            if (legacyIsEnabled != null) {
                return ((Boolean) legacyIsEnabled.invoke(null)).booleanValue();
            }
        } catch (Throwable ignored) {
            // fall through to the safe default
        }
        return false;
    }

    /** Enable or disable machine block updates on the current thread. */
    public static void setCurrentThreadEnabled(boolean enabled) {
        resolve();
        try {
            if (managerSetEnabled != null) {
                managerSetEnabled.invoke(manager, Boolean.valueOf(enabled));
                return;
            }
            if (legacySetEnabled != null) {
                legacySetEnabled.invoke(null, Boolean.valueOf(enabled));
            }
        } catch (Throwable ignored) {
            // ignore: the caller only uses this to pause background updates while rendering a preview
        }
    }
}

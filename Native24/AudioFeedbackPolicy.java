package com.fs.mesajlasma;

/** Pure incoming call sound and vibration policy; Android normal=2, vibrate=1, silent=0. */
final class AudioFeedbackPolicy {
    static boolean sound(int mode, int volume, boolean interruptionsAllowed, boolean wanted) {
        return mode == 2 && volume > 0 && interruptionsAllowed && wanted;
    }
    static boolean vibration(int mode, boolean interruptionsAllowed, boolean wanted) {
        return (mode == 1 || mode == 2) && interruptionsAllowed && wanted;
    }
    static boolean stopCall(String active, String expected, boolean visible) {
        return active != null && !active.isEmpty() && (active.equals(expected) || !visible);
    }
    private AudioFeedbackPolicy() {}
}

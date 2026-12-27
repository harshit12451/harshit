p = "p/app/src/main/java/com/dinzo/app/MainActivity.java"
s = open(p).read()
share = '''@JavascriptInterface public void shareImage(String b64, boolean share) {
  runOnUiThread(() -> {
    try {
      android.content.ContentValues v = new android.content.ContentValues();
      v.put("_display_name", "dinzo-" + System.currentTimeMillis() + ".png");
      v.put("mime_type", "image/png");
      if (android.os.Build.VERSION.SDK_INT >= 29) v.put("relative_path", "Pictures/DINZO");
      Uri u = getContentResolver().insert(android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
      try (java.io.OutputStream out = getContentResolver().openOutputStream(u)) { out.write(android.util.Base64.decode(b64, 0)); }
      if (share) startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("image/png")
        .putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION), "Share run"));
      else android.widget.Toast.makeText(MainActivity.this, "Saved to Gallery", 0).show();
    } catch (Exception e) { android.widget.Toast.makeText(MainActivity.this, "Could not save the image", 1).show(); }
  });
}
'''
for old, new in [("@JavascriptInterface public void stop()", share + "@JavascriptInterface public void stop()"),
                 ('w.loadUrl("https://harshit12451.github.io/harshit/");', 'w.clearCache(true);\nw.loadUrl("https://harshit12451.github.io/harshit/");')]:
    assert s.count(old) == 1, old
    s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
p = "p/app/src/main/java/com/dinzo/app/MainActivity.java"
s = open(p).read()
share = '''@JavascriptInterface public void shareImage(String b64, boolean share) {
  runOnUiThread(() -> {
    try {
      android.content.ContentValues v = new android.content.ContentValues();
      v.put("_display_name", "dinzo-" + System.currentTimeMillis() + ".png");
      v.put("mime_type", "image/png");
      if (android.os.Build.VERSION.SDK_INT >= 29) v.put("relative_path", "Pictures/DINZO");
      Uri u = getContentResolver().insert(android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
      try (java.io.OutputStream out = getContentResolver().openOutputStream(u)) { out.write(android.util.Base64.decode(b64, 0)); }
      if (share) startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("image/png")
        .putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION), "Share run"));
      else android.widget.Toast.makeText(MainActivity.this, "Saved to Gallery", 0).show();
    } catch (Exception e) { android.widget.Toast.makeText(MainActivity.this, "Could not save the image", 1).show(); }
  });
}
'''
for old, new in [("@JavascriptInterface public void stop()", share + "@JavascriptInterface public void stop()"),
                 ('w.loadUrl("https://harshit12451.github.io/harshit/");', 'w.clearCache(true);\nw.loadUrl("https://harshit12451.github.io/harshit/");')]:
    assert s.count(old) == 1, old
    s = s.replace(old, new)
open(p, "w").write(s)
print("patched")

# step counter
def sub(path, old, new):
    t = open(path).read()
    assert t.count(old) == 1, old
    open(path, "w").write(t.replace(old, new))

m = "p/app/src/main/AndroidManifest.xml"
sub(m, '<uses-permission android:name="android.permission.CAMERA"/>', '<uses-permission android:name="android.permission.CAMERA"/><uses-permission android:name="android.permission.ACTIVITY_RECOGNITION"/><uses-permission android:name="android.permission.FOREGROUND_SERVICE_HEALTH"/>')
sub(m, '<receiver android:name=".Ring"', '<service android:name=".Steps" android:exported="false" android:foregroundServiceType="health"/><receiver android:name=".Ring"')
sub(p, "@JavascriptInterface public void stop()", '''@JavascriptInterface public String startSteps() {
  if (getSystemService(android.hardware.SensorManager.class).getDefaultSensor(19) == null) return "nosensor";
  if (android.os.Build.VERSION.SDK_INT >= 29 && checkSelfPermission("android.permission.ACTIVITY_RECOGNITION") != 0) {
    requestPermissions(new String[]{"android.permission.ACTIVITY_RECOGNITION"}, 8); return "perm";
  }
  startForegroundService(new Intent(MainActivity.this, Steps.class).putExtra("new", true)); return "ok";
}
@JavascriptInterface public String stepsState() {
  android.content.SharedPreferences s = getSharedPreferences("steps", 0);
  long left = Math.max(0, s.getLong("start", 0) + 86400000L - System.currentTimeMillis());
  return "{\\"steps\\":" + s.getInt(Steps.day(), 0) + ",\\"left\\":" + left + "}";
}
@JavascriptInterface public void stop()''')

open("p/app/src/main/java/com/dinzo/app/Steps.java", "w").write('''package com.dinzo.app;
import android.app.*;
import android.content.*;
import android.hardware.*;
import android.os.*;
public class Steps extends Service implements SensorEventListener {
  static String day() { return new java.text.SimpleDateFormat("yyyyMMdd", java.util.Locale.US).format(new java.util.Date()); }
  private SensorManager sm;
  private boolean on;
  @Override public IBinder onBind(Intent i) { return null; }
  private Notification note(int n) {
    PendingIntent open = PendingIntent.getActivity(this, 2, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
    return new Notification.Builder(this, "s").setSmallIcon(R.mipmap.ic_launcher).setContentTitle("DINZO Step Counter")
      .setContentText(n + " steps today").setContentIntent(open).setOnlyAlertOnce(true).setOngoing(true).build();
  }
  @Override public int onStartCommand(Intent i, int f, int id) {
    SharedPreferences s = getSharedPreferences("steps", 0);
    getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel("s", "Step counter", NotificationManager.IMPORTANCE_LOW));
    if (i != null && i.getBooleanExtra("new", false)) {
      SharedPreferences.Editor e = s.edit().putLong("start", System.currentTimeMillis());
      if (!on) e.remove("last");
      e.apply();
    }
    try { startForeground(8, note(s.getInt(day(), 0))); } catch (Exception x) { stopSelf(); return START_NOT_STICKY; }
    if (!on) {
      sm = getSystemService(SensorManager.class);
      on = sm.registerListener(this, sm.getDefaultSensor(Sensor.TYPE_STEP_COUNTER), SensorManager.SENSOR_DELAY_NORMAL);
    }
    return START_STICKY;
  }
  @Override public void onSensorChanged(SensorEvent e) {
    SharedPreferences s = getSharedPreferences("steps", 0);
    if (System.currentTimeMillis() - s.getLong("start", 0) > 86400000L) { stopSelf(); return; }
    float now = e.values[0], last = s.getFloat("last", -1);
    int add = last < 0 ? 0 : (int) (now >= last ? now - last : now);
    int total = s.getInt(day(), 0) + add;
    s.edit().putFloat("last", now).putInt(day(), total).apply();
    getSystemService(NotificationManager.class).notify(8, note(total));
  }
  @Override public void onAccuracyChanged(Sensor x, int a) {}
  @Override public void onDestroy() { if (sm != null) sm.unregisterListener(this); }
}
''')
print("steps added")

# ask for physical activity at startup
sub(p, 'new String[]{"android.permission.POST_NOTIFICATIONS"}, 9', 'new String[]{"android.permission.POST_NOTIFICATIONS", "android.permission.ACTIVITY_RECOGNITION"}, 9')
print("startup permission added")

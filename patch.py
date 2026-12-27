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

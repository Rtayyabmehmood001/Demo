
[app]

title = NEXUS Calculator
package.name = nexuscalculator
package.domain = com.zyntrix

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,json

version = 1.0.0

requirements = python3,kivy==2.3.1

orientation = portrait
fullscreen = 0

icon.filename = assets/nexus.png

android.permissions = INTERNET
android.api = 35
android.minapi = 21
android.ndk = 25b
android.build_tools = 35.0.0
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1

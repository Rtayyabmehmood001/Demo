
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
android.api = 35
android.build_tools = 35.0.0
android.accept_sdk_license = True
android.permissions = INTERNET
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a

[buildozer]

log_level = 2
warn_on_root = 1

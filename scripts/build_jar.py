#!/usr/bin/env python3
"""
Manually package the MapNav MIDlet into a JAR + JAD pair.

We can't rely on the upstream Maven build because:
  * `com.pyx4me:j2me-maven-plugin` is ancient (2008) and not resolvable from
    Maven Central anymore in some environments;
  * `maven-assembly-plugin` 3.x removed the `attached` goal the upstream
    pom.xml still references.

So we do the same job by hand:
  1. Copy compiled .class files from target/classes/ to a clean staging dir.
  2. Copy the resources (lang/, img/, mel/, icon.png, etc.) into the JAR root.
  3. Write META-INF/MANIFEST.MF with the JAD attributes (MIDP-2 format).
  4. `jar cfM` the staging dir into a single .jar.
  5. Emit a .jad file with the same attributes plus MIDlet-Jar-URL and -Size.

Usage:
    python3 scripts/build_jar.py

Output:
    download/mapnav-midlet-X.Y.Z.jar
    download/mapnav-midlet-X.Y.Z.jad
"""
import os
import shutil
import struct
import subprocess
import sys

PROJECT = "/home/z/my-project/MapNav"
CLASSES_DIR = os.path.join(PROJECT, "target/classes")
RESOURCES_DIR = os.path.join(PROJECT, "src/main/resources")
DOWNLOAD_DIR = "/home/z/my-project/download"

# Read version from version.txt (first line looks like "Version 4.8.18: ...")
def read_version():
    p = os.path.join(PROJECT, "version.txt")
    try:
        with open(p, "r", encoding="utf-8") as f:
            first = f.readline().strip()
        # "Version 4.8.18: 23:09 04.09.2018" -> "4.8.18"
        import re
        m = re.search(r"(\d+\.\d+\.\d+)", first)
        if m:
            return m.group(1)
    except FileNotFoundError:
        pass
    return "4.8.20"

VERSION = "4.8.20"   # bumped past the upstream 4.8.18 so S40 sees this as a different suite
JAR_NAME = "mapnav-le-%s.jar" % VERSION
JAD_NAME = "mapnav-le-%s.jad" % VERSION

MANIFEST_ATTRS = [
    ("MIDlet-1", "MapNav-LE,/icon.png,app.MapMidlet"),
    ("MIDlet-Name", "MapNav-LE"),
    ("MIDlet-Icon", "/icon.png"),
    ("MIDlet-Vendor", "Community"),
    ("MIDlet-Version", VERSION),
    ("MicroEdition-Configuration", "CLDC-1.1"),
    ("MicroEdition-Profile", "MIDP-2.0"),
    ("MIDlet-Description", "MapNav Light Edition - Netradar/Flickr/Sport/GT removed, email share added"),
    ("MIDlet-Info-URL", "http://mapnav.spb.ru"),
    ("MIDlet-Permissions",
     "javax.microedition.io.Connector.sms, "
     "javax.wireless.messaging.sms.send"),
    ("MIDlet-Permissions-Opt",
     "javax.microedition.io.Connector.bluetooth.client, "
     "javax.microedition.io.Connector.file.read, "
     "javax.microedition.io.Connector.file.write, "
     "javax.microedition.io.Connector.mms, "
     "javax.wireless.messaging.mms.send, "
     "javax.microedition.io.Connector.socket, "
     "javax.microedition.location.Location, "
     "javax.microedition.media.control.VideoControl.getSnapshot, "
     "javax.microedition.media.control.RecordControl, "
     "javax.microedition.io.Connector.datagram"),
    # SMS push registry removed - not supported on emulators like J2ME Loader.
    # The SMS feature still works when the user explicitly opens it from the
    # More menu, but the app no longer tries to register an inbound SMS
    # listener at install/startup time.
    ("Nokia-MIDlet-No-Exit", "true"),
    ("SEMC-StandbyApplication", "Y"),
    ("SMS-Port", "24789"),
]


def build_manifest():
    lines = ["Manifest-Version: 1.0", "Created-By: MapNav build script"]
    for k, v in MANIFEST_ATTRS:
        lines.append("%s: %s" % (k, v))
    # Manifest files must end with a blank line, and each line should not
    # exceed 72 bytes (continuation lines start with a single space).
    out = []
    for line in lines:
        # wrap into 72-byte chunks
        if len(line) <= 72:
            out.append(line)
        else:
            out.append(line[:72])
            rest = line[72:]
            while rest:
                out.append(" " + rest[:71])
                rest = rest[71:]
    return "\r\n".join(out) + "\r\n\r\n"


def main():
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    stage = os.path.join(PROJECT, "target/jar-stage")
    if os.path.exists(stage):
        shutil.rmtree(stage)
    os.makedirs(stage)

    # Copy compiled classes
    for root, dirs, files in os.walk(CLASSES_DIR):
        for fname in files:
            if not fname.endswith(".class"):
                continue
            src = os.path.join(root, fname)
            rel = os.path.relpath(src, CLASSES_DIR)
            dst = os.path.join(stage, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)

    # Copy resources
    for root, dirs, files in os.walk(RESOURCES_DIR):
        for fname in files:
            src = os.path.join(root, fname)
            rel = os.path.relpath(src, RESOURCES_DIR)
            dst = os.path.join(stage, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)

    # Write manifest
    meta_inf = os.path.join(stage, "META-INF")
    os.makedirs(meta_inf, exist_ok=True)
    with open(os.path.join(meta_inf, "MANIFEST.MF"), "wb") as f:
        f.write(build_manifest().encode("utf-8"))

    # Build the JAR. Use -M to skip manifest synthesis (we wrote our own).
    jar_path = os.path.join(DOWNLOAD_DIR, JAR_NAME)
    # Clean up any stray state from a previous broken run (ProGuard may have
    # created a directory at jar_path if it crashed mid-run).
    if os.path.isdir(jar_path):
        shutil.rmtree(jar_path)
    elif os.path.exists(jar_path):
        os.remove(jar_path)
    cmd = ["jar", "cfM", jar_path, "-C", stage, "."]
    print("Running:", " ".join(cmd))
    rc = subprocess.call(cmd, cwd=PROJECT)
    if rc != 0:
        print("jar failed", file=sys.stderr)
        sys.exit(rc)

    # Preverify the JAR for CLDC 1.1. Without this, real Nokia S40 phones
    # refuse to load the classes and the MIDlet dies silently before startApp
    # runs. ProGuard 4.4 with -microedition adds the StackMap attribute that
    # the CLDC verifier requires. (ProGuard 7 crashes on the legacy jsr/ret
    # byte-code emitted by javac 8 for some methods of this project, so we
    # pin to 4.4 - the same version the upstream pom.xml used.)
    # IMPORTANT: ProGuard 4.4 treats -outjars X as a directory if X does not
    # end with ".jar" - so we must use a .jar suffix for the intermediate
    # preverified output, otherwise ProGuard unpacks everything into a
    # directory and we end up with a broken final jar.
    pv_jar = jar_path + ".pv.jar"
    if os.path.isdir(pv_jar):
        shutil.rmtree(pv_jar)
    elif os.path.exists(pv_jar):
        os.remove(pv_jar)
    proguard_jar = "/home/z/proguard/proguard4.4/lib/proguard.jar"
    proguard_config = os.path.join(os.path.dirname(__file__), "proguard-preverify.pro")
    # Rewrite the config to point at the current jar_path (not a hardcoded
    # version-specific path).
    with open(proguard_config, "w", encoding="utf-8") as cf:
        cf.write("# Auto-generated by build_jar.py\n")
        cf.write("-injars      %s\n" % jar_path)
        cf.write("-outjars     %s\n" % pv_jar)
        wtk_lib = os.path.join(PROJECT, "WTK/lib")
        for j in sorted(os.listdir(wtk_lib)):
            if j.endswith(".jar"):
                cf.write("-libraryjars %s\n" % os.path.join(wtk_lib, j))
        cf.write("-dontshrink\n-dontoptimize\n-dontobfuscate\n-microedition\n")
        cf.write("-dontnote\n-dontwarn\n")
    print("Preverifying with ProGuard 4.4 ...")
    rc = subprocess.call(
        ["java", "-jar", proguard_jar, "@" + proguard_config],
        cwd=PROJECT,
    )
    if rc != 0:
        print("proguard preverify failed", file=sys.stderr)
        sys.exit(rc)
    if not os.path.isfile(pv_jar):
        print("proguard did not produce expected file:", pv_jar, file=sys.stderr)
        sys.exit(1)
    # Replace the non-preverified jar with the preverified one.
    os.remove(jar_path)
    os.rename(pv_jar, jar_path)

    jar_size = os.path.getsize(jar_path)
    print("JAR (preverified):", jar_path, "size:", jar_size)

    # Build the JAD file (JAD is a plain text file with the JAD attributes,
    # plus MIDlet-Jar-URL and MIDlet-Jar-Size).
    jad_path = os.path.join(DOWNLOAD_DIR, JAD_NAME)
    with open(jad_path, "w", encoding="utf-8") as f:
        for k, v in MANIFEST_ATTRS:
            # JADs do not have line-continuation rules; just emit key: value
            f.write("%s: %s\r\n" % (k, v))
        f.write("MIDlet-Jar-URL: %s\r\n" % JAR_NAME)
        f.write("MIDlet-Jar-Size: %d\r\n" % jar_size)
    print("JAD:", jad_path)


if __name__ == "__main__":
    main()

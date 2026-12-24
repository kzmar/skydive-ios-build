#!/usr/bin/env python3
"""Skydive iPad 80. Replace patch_free_account.py in the build wrapper.
Usage: python3 patch_free_account.py upstream
Works on the pristine upstream commit pinned by the existing CI. Changes only
the build checkout. No downloads, account access or signing in this step.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

UPSTREAM = "1f26b54e2a99138ddcc600ef74f231076ba1f708"
# Original and final LF blob hashes. None denotes a new file.
FILES = {'Config/Activity.plist': ['1017f05b502c41b553c99d1ba46afa1826f9e98da847e4ddeaaf45919d4e9587', '4dbf91c32dd3e3a1640e5eadd772b06e60127dbcd4cd5578cb12e83073fa7219'],
         'Config/Info.plist': ['1a609bef532930d0faeb11d3f9c9e585b6ce773e72b3df3aaeb199961732e1f5', 'cdefa6ab19c04ead049bbaada45ec3500b7c06eb1ad82f5ac22c82cff1f8b6a4'],
         'Config/Project.xcconfig': ['48e6cc2a29e0596ae735e3cd0fdd18db65a3153409d3ca02bbc918a66acdc787', '02b0edef020db137c2003d4f3fd8a582fb16e894ae3529964af77987e3380e88'],
         'dependencies.json': ['28cc70b9fa85c09057b878ac5d0158146298db19fa2ce9790d680279a22680aa', '36be75148fd9ddc4989095024ef2823a037a9edf8db3935653ebcdb7f123960d'],
         'Examples/CellUseDemo/GlideAccount.swift': ['206085c37b84e3d78f90ec3e5a682acf79590b2944379e6498d135d5e5cad40f', 'da3147fba23cdc093a82ecd84c170e5e6abd1359401cd3849ba03b019f48224f'],
         'Examples/CellUseDemo/GlideCommands.swift': ['5027e269681ebfda8e9c7036737c31d46d9b6970bfe8fc25fe2591b1ff9d5b87', '75bb061b0205894d976f259690b9f106a121f41ea92ac6ac105b05885c7d74a7'],
         'Examples/CellUseDemo/GlideDiagnostics.swift': ['9ee249f74bd90decfabd112303ffae32c947d66554b1d4d6c4b49fe39e46b3a1', 'c3efde2dc0f7964d974bf9849d73a5404b288e96a1f09d04f65b6e35f66c5220'],
         'Examples/CellUseDemo/GlideHome.swift': ['1c5c6df880fb889c2e7086893c63b743df14076aa95223c7e6a4fba3427f8ac0', '1cc86eb20530f4254df3f02c41f31d51ae79aec23cfba38a048e7c0e5e372a8f'],
         'Examples/CellUseDemo/GlideLive.swift': ['be5eebfc6fc9e20ab9c4bf455aec59fa0e4d28725354149615ded8992e650cea', '4459e33e080090de320f95b0c80d53cea8d36130bc6d39c0ec2c8576f69c8fa0'],
         'Examples/CellUseDemo/GlideReconnect.swift': ['e6502d6029a0293b3f7fd15b416438cd27147e3bc71d3040203588b9bd6fa79b', '6e52ce142cf134a5d68936e5b85f06709f77cc006075a0aca1d32fa4da845bc5'],
         'Examples/CellUseDemo/PadScreen.swift': [None, '7bf16a7ad180b6aa11d7cf7ef3ce6c19a2098ee7e0cd25fcdb61af619f4e0160'],
         'Examples/CellUseDemo/PhoneSetup.swift': ['d81c5def0409c7c6d92d6294259629d8d6b98e062d1480f14995f57d4678819d', '54db73b32da0f91b3dbd9f8af94ea7fe2c67b3494e29d1ce3ef377ad3468d92d'],
         'Examples/CellUseDemo/ProbeModel.swift': ['f41ff66a59321fd576423f1422716289772be0954c40aa2d5c92b37d35fc6339', '30e6f682afec2776052d1eb9954cbb0fb51a8bce2b7ac12aa864da6d424af4a5'],
         'Examples/CellUseDemo/SkydiveRenderer.swift': ['762106efc621d488bb027f6e86e60dd57a5b0beb184f48a5df156f0b9440257e', '088f2bf1e99766a344b72e1ecf360473b04c9e39d4440485be0d1c4c25b0fca2'],
         'Patches/devicehub-media-diagnostics.patch': ['86b11d4a36a1c356c0c22cee583a183b2b78b8529ba8627cca1bebcc200d3218', '5d4cebe9520d473adf34941e8f24aab502e035958d0a47c592777a850f410ae5'],
         'project.yml': ['b5f63e457e5a480bf03951d6aa90edb56ce30f91d2262c9368098af56831b0c3', '1e5aec76b6f8d2404f3e97d02213f4625ab4f57c7721e7a30ceb6b2bebc6eb96'],
         'Scripts/build-glide-pairing.sh': ['3db982844ba7a360624c1245f68db8a0829dc255972f255b92897e5084e4452e', '91f3552cde896570ee4bdfd3995098fdaaaee6c43f4737a00b04343a73b17135'],
         'Scripts/build-macos.sh': ['ac8e9afbc73e05fa4c60f8a7ac21e4f55b0b2302b7a624acfee96a2ba1215e5c', '6102567e8c07a4d4d34b4a7ac6cb3b4aa0b33b7da4d1f66e00273ad583809599'],
         'Scripts/pad-native.py': [None, '736c72464be049ef3ca76d2f161a037796c8c841e61c0af4826b8f6263c713b7'],
         'Scripts/PadChecks.swift': [None, 'dec0831314f208ed1bae9de89ccc22219c0deea8834ff1159e7fa3057d33f10f'],
         'Scripts/test-diagnostics.sh': ['4f078bd03358ff3f0e5e95c15353a7778ed316a395b1a9460a197a093926bb22', '86258a5728d08b3800f70370a5bfb20370bee0509c44e74b18461f6c7be5222c'],
         'Scripts/test-pad.py': [None, '97bf1f178a20941d635185d778cb3b3207843a307e22528e5e5a4db7c786ba0b'],
         'Scripts/test-renderer.sh': ['8694ed36157ed970c0b15181c103f03990eb28a74210ee99a0b48d044949bb35', 'cdbde68959289c8c3ae873e851dcbf8a9c3fd7f7fb25e0975bc82ff3efc37be3']}

PATCH = r"""diff --git a/Config/Activity.plist b/Config/Activity.plist
--- a/Config/Activity.plist
+++ b/Config/Activity.plist
@@ -8,7 +8,7 @@
   <key>CFBundleInfoDictionaryVersion</key><string>6.0</string>
   <key>CFBundleDisplayName</key><string>Skydive</string>
   <key>CFBundleShortVersionString</key><string>0.30.0</string>
-  <key>CFBundleVersion</key><string>76</string>
+  <key>CFBundleVersion</key><string>80</string>
   <key>NSExtension</key><dict>
     <key>NSExtensionPointIdentifier</key><string>com.apple.widgetkit-extension</string>
   </dict>
diff --git a/Config/Info.plist b/Config/Info.plist
--- a/Config/Info.plist
+++ b/Config/Info.plist
@@ -8,11 +8,11 @@
   <key>CFBundleName</key><string>$(PRODUCT_NAME)</string>
   <key>CFBundlePackageType</key><string>APPL</string>
   <key>CFBundleShortVersionString</key><string>0.30.0</string>
-  <key>CFBundleVersion</key><string>76</string>
+  <key>CFBundleVersion</key><string>80</string>
   <key>UIBackgroundModes</key><array><string>audio</string><string>processing</string></array>
   <key>BGTaskSchedulerPermittedIdentifiers</key><array><string>$(PRODUCT_BUNDLE_IDENTIFIER).probe.*</string></array>
   <key>NSMicrophoneUsageDescription</key><string>Share your voice with OpenAI during a live session.</string>
-  <key>NSLocalNetworkUsageDescription</key><string>Skydive uses the local network to find and pair with this iPhone so you can control it by voice.</string>
+  <key>NSLocalNetworkUsageDescription</key><string>Skydive uses the local network to find and pair with this device so you can control it by voice.</string>
   <key>NSBonjourServices</key><array>
     <string>_remotepairing-pairable-host._tcp</string>
     <string>_remotepairing._tcp</string>
@@ -23,6 +23,12 @@
   <key>UILaunchScreen</key><dict/>
   <key>UIApplicationSceneManifest</key><dict><key>UIApplicationSupportsMultipleScenes</key><false/></dict>
   <key>UISupportedInterfaceOrientations</key><array><string>UIInterfaceOrientationPortrait</string></array>
+  <key>UISupportedInterfaceOrientations~ipad</key><array>
+    <string>UIInterfaceOrientationPortrait</string>
+    <string>UIInterfaceOrientationPortraitUpsideDown</string>
+    <string>UIInterfaceOrientationLandscapeLeft</string>
+    <string>UIInterfaceOrientationLandscapeRight</string>
+  </array>
   <key>UIRequiredDeviceCapabilities</key><array><string>arm64</string></array>
   <key>LSRequiresIPhoneOS</key><true/>
 </dict></plist>
diff --git a/Config/Project.xcconfig b/Config/Project.xcconfig
--- a/Config/Project.xcconfig
+++ b/Config/Project.xcconfig
@@ -1,3 +1,3 @@
-PROBE_BUNDLE_ID = com.raynan.celluse
+PROBE_BUNDLE_ID = com.moabd58.skydive
 PROBE_TEAM =
 #include? "Local.xcconfig"
diff --git a/dependencies.json b/dependencies.json
--- a/dependencies.json
+++ b/dependencies.json
@@ -10,7 +10,7 @@
     },
     "probePatch": {
       "path": "Patches/devicehub-media-diagnostics.patch",
-      "sha256": "86b11d4a36a1c356c0c22cee583a183b2b78b8529ba8627cca1bebcc200d3218",
+      "sha256": "5d4cebe9520d473adf34941e8f24aab502e035958d0a47c592777a850f410ae5",
       "files": {
         "Packages/DeviceHubKit/Sources/DeviceHubMedia/DeviceHubMedia.swift": {
           "before": "af3f4f88be05ee72d52458fc3462a8b25dfd83205248576695743bc23dcf3ccc",
@@ -63,6 +63,10 @@
         "Sources/DeviceHubLive/DeviceHubNativeSessionExecutor.swift": {
           "before": "524e578eacba0b41f47b8aa01d59493d6722a0fe37ff262bfa92687102b74a16",
           "after": "a561f17c2bfebffafd1dde48f722f1cbd8458c21629b1565fbecf881ad61ac70"
+        },
+        "Packages/DeviceHubKit/Sources/DeviceHubTransport/RemoteSessionOperation.swift": {
+          "before": "43ab9d0f17eb4faa81cb7536f76fd7495d94556bf0cf821ee5f48c1956ec701f",
+          "after": "bf93836b18293e2e6c2723af60d0062d16d906aef7dc27a07e75100e319e4161"
         }
       }
     }
diff --git a/Examples/CellUseDemo/GlideAccount.swift b/Examples/CellUseDemo/GlideAccount.swift
--- a/Examples/CellUseDemo/GlideAccount.swift
+++ b/Examples/CellUseDemo/GlideAccount.swift
@@ -175,7 +175,7 @@
         return snapshot
     }

-    func answer(_ sdp: String, width: Int, height: Int, pairedLaunchAvailable: Bool) async throws -> String {
+    func answer(_ sdp: String, width: Int, height: Int, pairedLaunchAvailable: Bool, tablet: Bool = false) async throws -> String {
         if let current = session, let expiry = current.expires, expiry.timeIntervalSinceNow < 90 {
             try await renew(current)
         }
@@ -207,14 +207,18 @@
         After verifying the drop, use Home to finish editing if needed.
         Verify the final placement, and never move another icon to make room.
         """ + '"""' + r"""
+        let form = tablet ? "an iPad" : "an iPhone"
+        let aspect = width > height ? "landscape" : "portrait"
+        let layout = tablet ? "Use the current iPad image. Check the Dock, sidebars and active window. Never assume an iPhone layout." : ""
         let session: [String:Any] = ["type":"skydive","computer":computer,"context":""" + '"""' + r"""
-        You control an iPhone in portrait at \(width)x\(height) pixels. Wait for the user's spoken instruction.
+        You control \(form) in \(aspect) at \(width)x\(height) pixels. Wait for the user's spoken instruction.
         You start inside Skydive on its listening screen. Do nothing until the user speaks. Never tap Skydive controls.
         \(launch)
         \(shortcut)
         For visual navigation to another app from Skydive, issue computer.press with key home and wait for the Home Screen.
         Carry out the complete spoken request, including follow-up steps after opening an app.
-        Coordinates are absolute image pixels from the top left. A left click taps. Drag to swipe. Use computer.text for short ASCII text.
+        Coordinates are absolute image pixels from the top left. Use one left click (count 1, no modifiers) at the visible center of the target. Stay outside the protected top 5.5% and bottom 5% bands. Wait for a fresh image after each tap. Never retry blindly or tap a guessed target.
+        \(layout) Drag to swipe. Use computer.text for short ASCII text.
         For vertical lists use computer.scroll instead of drags. Use negative dy for later rows, positive for earlier.
         Use one step at a time: magnitude 2 for a fine correction (8%), 8 for normal (25%), 20 for far (64%).
         After a scroll wait for a new image. Never queue taps or extra scrolls based on the old screen.
@@ -223,9 +227,9 @@
         Only send a computer.ink text1 reply when the user asked a question, explicitly asked you to say or respond with something (e.g. "say hi"), or when you hit an issue, blocker, or need to ask the user a clarifying question (prefix issues/questions for the user with [help], otherwise use plain text).
         NEVER send computer.ink or [done] just to confirm, narrate, or announce completed UI actions the user can already see (e.g. never say "went to home screen", "opened Spotify", "tapped X", "scrolled", or "done"). Perform UI action requests silently and wait for the next instruction.
         When you do reply, send one computer.ink text1 command immediately—never call computer.annotations.clear after replying, and do not add extra waits or inspect calls before answering.
-        Lead with a complete, standalone answer or question in 50 characters or fewer for the Dynamic Island. Put the key fact first. Avoid filler.
+        Lead with a complete, standalone answer or question in 50 characters or fewer for the short preview. Put the key fact first. Avoid filler.
         For simple answers or questions, stop there. If details are needed, add them after a newline in the SAME reply. Keep critical caveats in the first line.
-        The iPhone displays this text in the Dynamic Island. Do not draw shapes or type answers into apps.
+        Skydive shows replies in its inbox. Do not draw shapes or type answers into apps.
         Never include credentials or sensitive personal details in replies.
         For alarms, check AM/PM, the requested bounds and each switch. Only tap matching switches that need changing.
         Before scrolling, handle EVERY fully visible matching alarm that needs changing, in order, without centering rows.
@@ -234,7 +238,7 @@
         After a stale tap, look again and continue with any remaining targets. Never repeat a switch tap without verifying its current state.
         Report a blocker once, then listen. A new spoken request supersedes a previous blocker. Do not repeat help or wait for a UI dismissal.
         Only for other apps or after a failed direct launch, first check the current screen, Home Screen and Dock for its visible icon and tap it directly. Otherwise use Home or show_desktop to leave the current app, then the spotlight hotkey
-        on Home to open iPhone Search. \(search)
+        on Home to open system Search. \(search)
         Do not use browser links, URL schemes, web search results or macOS keyboard shortcuts. Verify each screen change before continuing.
         If iOS asks for permission or confirmation, wait for the user to decide.
         Inside Spotify, dismiss Now Playing with the top-left down arrow or a downward drag before using bottom tabs.
diff --git a/Examples/CellUseDemo/GlideCommands.swift b/Examples/CellUseDemo/GlideCommands.swift
--- a/Examples/CellUseDemo/GlideCommands.swift
+++ b/Examples/CellUseDemo/GlideCommands.swift
@@ -1,5 +1,11 @@
 import Foundation
 import CellUse
+
+// Fixed categories only. Do not include command data in errors.
+enum GlidePointerFailure: String, Error {
+    case outsideImage, missingPoint, malformedAxis, unsupportedButton, multipleClicks
+    case edgeBand, modifiers, activeDrag
+}

 struct GlideCursor {
     let width: Int
@@ -54,6 +60,7 @@
             let p = try point(x,y)
             return [.touch(x:p.x,y:p.y,phase:.began)]
         }
+        if kind == "computer.click" { throw GlidePointerFailure.activeDrag }
         switch kind {
         case "computer.move":
             let a = try point(x,y)
@@ -92,19 +99,30 @@
             let axis = value as? [String:Any]
             var n = value as? Double ?? axis?["absolute"] as? Double
             if let delta = axis?["relative"] as? Double, let previous { n = previous + delta }
-            guard let n, n.isFinite, n >= 0, n < Double(limit) else { throw invalid }
+            guard let n, n.isFinite else { throw GlidePointerFailure.malformedAxis }
+            guard n >= 0, n < Double(limit) else { throw GlidePointerFailure.outsideImage }
             return n
         }
-        guard (command["modifiers"] as? [Any] ?? []).isEmpty else { throw invalid }
+        guard command["modifiers"] == nil || (command["modifiers"] as? [Any])?.isEmpty == true else {
+            throw GlidePointerFailure.modifiers
+        }
         switch command["type"] as? String {
         case "computer.move","computer.click":
             let a = try axis(command["x"],x,width)
             let b = try axis(command["y"],y,height)
+            if command["type"] as? String == "computer.move" {
+                x = a; y = b
+                return nil
+            }
+            guard let a, let b else { throw GlidePointerFailure.missingPoint }
+            if let button = command["button"], (button as? String) != "left" {
+                throw GlidePointerFailure.unsupportedButton
+            }
+            for field in ["count","clicks"] {
+                if let count = command[field], count as? Int != 1 { throw GlidePointerFailure.multipleClicks }
+            }
+            guard (0.055...0.95).contains(b/Double(height)) else { throw GlidePointerFailure.edgeBand }
             x = a; y = b
-            if command["type"] as? String == "computer.move" { return nil }
-            guard let a, let b, (command["button"] as? String ?? "left") == "left",
-                  ((command["count"] ?? command["clicks"]) as? Int ?? 1) == 1,
-                  (0.055...0.95).contains(b/Double(height)) else { throw invalid }
             return .tap(x:a/Double(width),y:b/Double(height))
         case "computer.drag","computer.hold":
             let button = (command["button"] ?? command["key"]) as? String
diff --git a/Examples/CellUseDemo/GlideDiagnostics.swift b/Examples/CellUseDemo/GlideDiagnostics.swift
--- a/Examples/CellUseDemo/GlideDiagnostics.swift
+++ b/Examples/CellUseDemo/GlideDiagnostics.swift
@@ -60,9 +60,31 @@
         var link: LinkPath?
         var pickupMs: Int?
         var serviceMs: Int?
+        var declinedReason: String?
+        var firstCaptureMs: Int?
+        var sampledChange: String?
     }
     // Never persist event identifiers, free-form messages or server payloads.
+    var screenDescription: String?
+    var observedFrames: Int?
+    var layoutInterrupted: Bool?
     var serviceCode: String?
+
+    // Manually allow-list fields. Never export identifiers, account data,
+    // input coordinates, screenshot contents, commands or free-form replies.
+    var testSummary: String {
+        var lines = ["Skydive / build \(build ?? "?") / \(durationMs) ms",
+                     screenDescription ?? "No geometry",
+                     "layoutChanged=\(layoutInterrupted == true) stalls=\(stalls) end=\(end?.rawValue ?? "-")",
+                     "observed=\(observedFrames ?? 0) sent=\(frames) meanAgeMs=\(meanFrameAgeMs)",
+                     "atMs action result localMs firstMs screenMs change reason queueMs"]
+        func ms(_ n: Int?) -> String { n.map { String($0) } ?? "-" }
+        for event in actions where event.notice == nil && event.kind != .feedback {
+            let screen = event.timedOut == true ? "timeout" : ms(event.screenMs)
+            lines.append("\(event.atMs) \(event.kind.rawValue) \(event.result.rawValue) \(event.durationMs) \(ms(event.firstCaptureMs)) \(screen) \(event.sampledChange ?? "-") \(event.declinedReason ?? "-") \(ms(event.queueMs))")
+        }
+        return lines.joined(separator:"\n")
+    }
     var errorReferencesLastReply: Bool?
     var errorAfterReplyMs: Int?
     var errorQueueMs: Int?
@@ -159,6 +181,34 @@
         }
     }
     private var report = GlideReport()
+    private var lastCapture = Date.distantPast
+    private var tapStarted: Date?
+    func screenLayout(_ label: String) {
+        lastCapture = .distantPast
+        tapStarted = nil
+        report.screenDescription = label
+        report.observedFrames = 0
+    }
+    func layoutChanged() { report.layoutInterrupted = true }
+    func declinedPointer(_ category: String) {
+        guard let i = report.actions.indices.last else { return }
+        report.actions[i].declinedReason = category
+    }
+    func waitingForTap(at date: Date) { tapStarted = date }
+    func captured(at date: Date) {
+        guard date > lastCapture else { return }
+        lastCapture = date
+        report.observedFrames? += 1
+        guard let started = tapStarted, date > started,
+              let i = report.actions.lastIndex(where:{ $0.result == .accepted && $0.kind == .click }) else { return }
+        report.actions[i].firstCaptureMs = Int(date.timeIntervalSince(started)*1000)
+        tapStarted = nil
+    }
+    func tapEvidence(_ category: String?) {
+        guard let i = report.actions.lastIndex(where:{ $0.result == .accepted && $0.kind == .click }) else { return }
+        report.actions[i].sampledChange = category
+        tapStarted = nil
+    }
     private var origin = 0.0, lastWrite = 0.0
     private var sharingSince: Int?
     private var stalled = false
diff --git a/Examples/CellUseDemo/GlideHome.swift b/Examples/CellUseDemo/GlideHome.swift
--- a/Examples/CellUseDemo/GlideHome.swift
+++ b/Examples/CellUseDemo/GlideHome.swift
@@ -1,4 +1,5 @@
 import SwiftUI
+import UIKit
 import SafariServices
 import UniformTypeIdentifiers

@@ -58,11 +59,11 @@
         }
         if live.active { return "Connecting…" }
         if account.busy { return account.code.isEmpty ? "Connecting…" : "Approve on OpenAI" }
-        if !account.signedIn { return "Talk to your iPhone" }
-        return canStart ? "Ready to dive?" : "Connect this iPhone"
+        if !account.signedIn { return "Talk to your device" }
+        return canStart ? "Ready to dive?" : "Connect this device"
     }
     private var subtitle: String {
-        if reconnect != nil { return "Keep your iPhone upright while Skydive connects." }
+        if reconnect != nil { return "Keep your device steady while Skydive connects." }
         if let issue = live.issue { return issue.hint }
         if live.active { return live.quietInput || live.paused ? live.message : live.note?.text ?? live.message }
         if account.busy {
@@ -77,7 +78,7 @@
         if live.active { return "Stop session" }
         if account.busy { return "Cancel sign-in" }
         if !account.signedIn { return "Connect ChatGPT" }
-        return canStart ? "Start session" : "Set up phone control"
+        return canStart ? "Start session" : "Set up device control"
     }

     private func handleShortcut() {
@@ -108,30 +109,38 @@
             defer { reconnect = nil }
             do {
                 guard !Task.isCancelled else { return }
+                PadTrace.shared.event(.restore)
+                let proof: PadScreen?
                 let meter = Task { await account.usage() }
-                do { try await model.restorePhone() }
-                catch { meter.cancel(); throw error }
+                do {
+                    try await model.restorePhone()
+                    PadTrace.shared.event(.restored)
+                    proof = try await PadStartup.settle(model)
+                }
+                catch { PadTrace.shared.failure(error); meter.cancel(); throw error }
                 guard !Task.isCancelled, phase == .active, !model.backgrounded, account.signedIn else {
                     meter.cancel()
+                    PadTrace.shared.event(.interrupted)
                     if !model.closing { await model.stop() }
                     return
                 }
-                live.start(model,account,meter:meter,tappedAt:tap)
+                live.start(model,account,meter:meter,tappedAt:tap,proof:proof)
+                if !live.active && !model.closing && model.hasSession { await model.stop() }
             } catch {
                 guard !Task.isCancelled else { return }
                 switch error as? GlideReconnectError {
                 case .pairing, .choose: setup = true
                 case .tunnel: problem = "Enable SkyDive in WireGuard and close other local relays using port 51820."
                 case .network: problem = "Check Wi-Fi and Skydive’s Local Network permission, then try again."
-                case .portrait: problem = "Hold your iPhone upright and tap Start again."
+                case .portrait: problem = "Check screen orientation and tap Start again."
                 case .busy: problem = "Phone control is busy. Try again in a moment."
                 default:
                     switch model.lastFailure {
                     case .needsPairing, .corruptPairingRecord, .peerAuthenticationFailed:
                         problem = "Skydive couldn’t verify your pairing. Open Settings, then Phone control to pair again."
                     case .developerModeDisabled: problem = "Turn on Developer Mode in Settings under Privacy & Security."
-                    case .deviceLocked: problem = "Unlock this iPhone and try again."
-                    default: problem = "Skydive couldn’t reach this iPhone. Check Wi-Fi and tap Start to retry."
+                    case .deviceLocked: problem = "Unlock this device and try again."
+                    default: problem = "Skydive couldn’t reach this device. [diag] route: \(model.routeMessage) | discovery: \(model.discoveryMessage) | devices: \(model.devices.count) reachable: \(model.devices.filter { $0.reachability == .reachable }.count) | failure: \(String(describing: model.lastFailure)) | error: \(String(describing: error))"
                     }
                 }
             }
@@ -313,7 +322,7 @@
             }
             Button("Cancel",role:.cancel) {}
         } message: {
-            Text("Sign in on OpenAI’s page. You may see Codex access. This client is unofficial and saves your sign-in in this iPhone’s Keychain until you sign out. Your screen and microphone stay off during sign-in.")
+            Text("Sign in on OpenAI’s page. You may see Codex access. This client is unofficial and saves your sign-in in this device’s Keychain until you sign out. Your screen and microphone stay off during sign-in.")
         }
         .alert("Share screen and microphone?",isPresented:$share) {
             Button("Start listening") { shareConsent = true; startSession() }
@@ -339,19 +348,23 @@
     @AppStorage("skydive.shareConsent.v2") private var consent = false
     @AppStorage("launch.disabled") private var launchDisabled = false
     @AppStorage("launch.alarmRoutine") private var alarmRoutine = false
+    @ObservedObject private var trace = PadTrace.shared
     @State private var checkingPhone = false
     @State private var screenCheck = ""
     @State private var confirmSignOut = false

     private func runPhoneCheck() async {
         defer { checkingPhone = false }
+        PadTrace.shared.event(.captureTest)
         screenCheck = "Checking screen capture…"
         do {
             try await model.restorePhone()
+            let proof = try await PadStartup.settle(model)
             try Task.checkCancellation()
-            screenCheck = "Screen capture is working."
+            screenCheck = PadStartup.inspect(model,trace:true,proof:proof).message
         } catch {
-            screenCheck = "Couldn’t connect. Check Phone control and try again."
+            PadTrace.shared.failure(error)
+            screenCheck = "Couldn’t connect. Check Device control and try again."
         }
         if !model.closing && (model.hasSession || model.connecting) { await model.stop() }
     }
@@ -367,22 +380,24 @@
             Form {
                 Section {
                     Button { destination = .phone } label: {
-                        Label("Phone control",systemImage:"iphone")
-                    }
-                    NavigationLink {
-                        Form {
-                            Section("Set up the Action Button") {
-                                Text("1. Open iPhone Settings and choose Action Button.")
-                                Text("2. Swipe to Shortcut, then tap Choose a Shortcut.")
-                                Text("3. Search for Start Skydive and select it.")
-                            }
-                            Section {
-                                Text("Press and hold the Action Button to open Skydive. Unlock your iPhone if asked.")
-                                Text("Once set up, this starts sharing your screen and microphone with OpenAI. Your sharing confirmation setting still applies.")
-                            }
-                        }.navigationTitle("Action Button")
-                    } label: {
-                        Label("Action Button",systemImage:"button.vertical.left.press")
+                        Label("Device control",systemImage:UIDevice.current.userInterfaceIdiom == .pad ? "ipad" : "iphone")
+                    }
+                    if UIDevice.current.userInterfaceIdiom == .phone {
+                        NavigationLink {
+                            Form {
+                                Section("Set up the Action Button") {
+                                    Text("1. Open iPhone Settings and choose Action Button.")
+                                    Text("2. Swipe to Shortcut, then tap Choose a Shortcut.")
+                                    Text("3. Search for Start Skydive and select it.")
+                                }
+                                Section {
+                                    Text("Press and hold the Action Button to open Skydive. Unlock your device if asked.")
+                                    Text("Once set up, this starts sharing your screen and microphone with OpenAI. Your sharing confirmation setting still applies.")
+                                }
+                            }.navigationTitle("Action Button")
+                        } label: {
+                            Label("Action Button",systemImage:"button.vertical.left.press")
+                        }
                     }
                     NavigationLink { MicrophoneCheck() } label: {
                         Label("Test microphone",systemImage:"mic")
@@ -402,19 +417,33 @@
                     }
                 }
                 ReplyPreferences()
+                if UIDevice.current.userInterfaceIdiom == .pad {
+                    Section {
+                        Toggle("USB diagnostics",isOn:$trace.enabled)
+                        if trace.enabled {
+                            Text(trace.lines.suffix(6).joined(separator:"\n"))
+                                .font(.caption.monospaced()).textSelection(.enabled)
+                            ShareLink(item:trace.lines.joined(separator:"\n")) {
+                                Label("Share test steps",systemImage:"square.and.arrow.up")
+                            }
+                        }
+                    } footer: {
+                        Text("Shows the last 6 steps. Up to 60 steps can be shared. Timings, orientation, sizes, error codes and click status also go to the system log. Turn off to clear the in-app list. Resets on app restart.")
+                    }
+                }
                 Section {
                     Button { checkingPhone = true } label: {
                         HStack {
-                            Label("Test phone control",systemImage:"checkmark.circle")
+                            Label("Test screen capture",systemImage:"checkmark.circle")
                             Spacer()
                             if checkingPhone { ProgressView() }
                         }
                     }
                     if !screenCheck.isEmpty {
-                        Label(screenCheck,systemImage:"iphone").font(.subheadline)
+                        Label(screenCheck,systemImage:"viewfinder").font(.subheadline)
                     }
                 } footer: {
-                    Text("Tests screen capture on this iPhone using the local VPN. No ChatGPT session starts.")
+                    Text("Checks capture over the local VPN. A brief black and white strip may appear to check image rotation. No tap is issued and no ChatGPT session starts. To rotate, stop the live session and start again.")
                 }
                 if account.signedIn {
                     if consent {
@@ -455,7 +484,7 @@
             }
             .alert("Couldn’t sign out",isPresented:$logoutError) {
                 Button("OK",role:.cancel) {}
-            } message: { Text("Unlock your iPhone and try again.") }
+            } message: { Text("Unlock your device and try again.") }
         }
         .multilineTextAlignment(.leading)
     }
@@ -573,6 +602,14 @@
                         footer: { Text("Frame processing includes resizing and duplicate checks. Input timing excludes startup and the final voice reply.") }
                     }
                     Section("Session") {
+                        if let layout = run.screenDescription {
+                            LabeledContent("Capture → stream",value:layout)
+                            LabeledContent("Observed / submitted",value:"\(run.observedFrames ?? 0) / \(run.frames)")
+                            if run.layoutInterrupted == true {
+                                Text("Orientation or size changed. Start a new session.").foregroundStyle(.orange)
+                            }
+                            ShareLink(item:run.testSummary) { Label("Share test summary",systemImage:"square.and.arrow.up") }
+                        }
                         LabeledContent("End reason",value:run.end?.rawValue ?? "Incomplete report")
                         if let code = run.serviceCode {
                             LabeledContent("Service error",value:code)
@@ -589,7 +626,7 @@
                         if let ms = run.firstSoundMs { LabeledContent("Start to first sound",value:"\(ms) ms") }
                         if let ms = run.connectionMs { LabeledContent("Live connection",value:"\(ms) ms") }
                         LabeledContent("Audio interruptions",value:String(run.interruptions))
-                        LabeledContent("Screen frames per second",value:String(format:"%.1f",run.fps))
+                        LabeledContent("Submitted frames per second",value:String(format:"%.1f",run.fps))
                         LabeledContent("Average frame age",value:"\(run.meanFrameAgeMs) ms")
                         LabeledContent("Control stalls",value:String(run.stalls))
                     }
@@ -609,7 +646,7 @@
                             }
                         if failed { Text("Couldn’t delete the report.") }
                     } footer: {
-                        Text("The last 20 runs stay on this iPhone. Reports contain timing and action categories, never screenshots, audio, typed text or replies.")
+                        Text("The last 20 reports stay on this device. Test summaries include dimensions, timing and action categories, without screenshots, audio, touch positions, typed text or replies.")
                     }
                 } else {
                     Text("No report yet. Your next live session will save a report here.")
@@ -643,11 +680,14 @@
             }
             if action.notice == nil {
                 Text("\(action.result.rawValue) · \(action.durationMs) ms")
+                if let reason = action.declinedReason { Text("Rejected · \(reason)").foregroundStyle(.orange) }
+                if let ms = action.firstCaptureMs { Text("First capture after tap · \(ms) ms") }
+                if let diff = action.sampledChange { Text("Visual sample · \(diff)") }
                 if let link = action.link { Text(link.label) }
                 if let pickup = action.pickupMs, let service = action.serviceMs {
                     Text("Pickup \(pickup) ms · App service \(service) ms")
                 }
-                if let ms = action.screenMs { Text("Screen updated in \(ms) ms") }
+                if let ms = action.screenMs { Text("Frame submitted in \(ms) ms") }
                 if action.timedOut == true { Text("Screen update timed out").foregroundStyle(.orange) }
                 if let delay = action.queueMs, delay > 0 { Text("Queued for \(delay) ms") }
             }
diff --git a/Examples/CellUseDemo/GlideLive.swift b/Examples/CellUseDemo/GlideLive.swift
--- a/Examples/CellUseDemo/GlideLive.swift
+++ b/Examples/CellUseDemo/GlideLive.swift
@@ -8,6 +8,151 @@
 import DeviceHubMedia
 import Foundation
 @preconcurrency import WebRTC
+import Combine
+import OSLog
+
+// Volatile, opt-in troubleshooting. Never pass server messages or user input here.
+@MainActor final class PadTrace: ObservableObject {
+    static let shared = PadTrace()
+    private let log = Logger(subsystem:"app.skydive.diagnostics",category:"PadTrace")
+    @Published private(set) var lines = [String]()
+    @Published var enabled = false {
+        didSet {
+            lines.removeAll()
+            if enabled { event(.enabled) }
+        }
+    }
+    enum Stage: String {
+        case enabled, captureTest, restore, restored, interrupted, noFrame, stale, noWindow
+        case calibrating, corrected, unverified, sizeMismatch, captureReady, controlUnavailable, microphone, webRTC, aiRequest
+        case channel, connected, layoutChanged, failed, stopped, click, nextFrame
+    }
+    private var start = ProcessInfo.processInfo.systemUptime
+    func event(_ stage: Stage, detail: String = "") {
+        guard enabled else { return }
+        let now = ProcessInfo.processInfo.systemUptime
+        if stage == .enabled || stage == .restore || stage == .captureTest { start = now }
+        let line = String(Int((now - start) * 1000)) + "ms " + stage.rawValue + (detail.isEmpty ? "" : " " + detail)
+        if lines.count >= 60 { lines.removeFirst() }
+        lines.append(line)
+        log.info("SkyPad80 \(line, privacy: .public)")
+    }
+    func failure(_ error: Error) {
+        if let e = error as? GlideReconnectError { event(.failed,detail:String(describing:e)) }
+        else { event(.failed,detail:String((error as NSError).code)) }
+    }
+}
+
+// Sample only the active app window. A physical orientation can be stale
+// while an iPad lies flat or the interface has rotation lock enabled.
+@MainActor enum PadStartup {
+    static var activeWindow: UIWindow? {
+        let windows = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.filter {
+            $0.activationState == .foregroundActive && $0.session.role == .windowApplication &&
+                $0.windows.contains(where: { $0.isKeyWindow })
+        }
+        guard windows.count == 1, let scene = windows.first else { return nil }
+        return scene.windows.first(where: { $0.isKeyWindow })
+    }
+
+    static var side: ScreenOrientation? {
+        guard let scene = activeWindow?.windowScene else { return nil }
+        // UIKit names the direction of the interface. DeviceHub names the physical side.
+        switch scene.effectiveGeometry.interfaceOrientation {
+        case .portrait: return .portrait
+        case .portraitUpsideDown: return .portraitUpsideDown
+        case .landscapeLeft: return .landscapeRight
+        case .landscapeRight: return .landscapeLeft
+        default: return nil
+        }
+    }
+
+    static func inspect(_ model: ProbeModel, trace: Bool = false, proof: PadScreen? = nil) -> (layout: PadScreen?, message: String) {
+        guard let f = model.latestFrame else {
+            if trace { PadTrace.shared.event(.noFrame) }
+            return (nil,"No capture available. Retry screen capture.")
+        }
+        let tablet = UIDevice.current.userInterfaceIdiom == .pad
+        let view = tablet ? side : nil
+        let raw = f.metadata.orientation
+        let width = f.image.width, height = f.image.height
+        let detail = "\(width)×\(height) · sensor \(raw) · view \(view.map { String(describing:$0) } ?? "unknown")"
+        guard (0...1.5).contains(-f.metadata.receivedAt.timeIntervalSinceNow) else {
+            if trace { PadTrace.shared.event(.stale,detail:detail) }
+            return (nil,"Stale capture · " + detail)
+        }
+        guard !tablet || view != nil else {
+            if trace { PadTrace.shared.event(.noWindow,detail:detail) }
+            return (nil,"No active iPad window · " + detail)
+        }
+        if let proof, tablet, view == proof.orientation, proof.matches(width,height,raw) {
+            if trace { PadTrace.shared.event(.captureReady,detail:detail) }
+            return (proof,"Capture ready · " + proof.label)
+        }
+        guard let layout = PadScreen(width:width,height:height,orientation:raw,tablet:tablet,displayed:view) else {
+            if trace { PadTrace.shared.event(.sizeMismatch,detail:detail) }
+            return (nil,"Check screen size and orientation · " + detail)
+        }
+        if trace { PadTrace.shared.event(.captureReady,detail:detail) }
+        return (layout,"Capture ready · " + layout.label)
+    }
+
+    static func settle(_ model: ProbeModel) async throws -> PadScreen? {
+        // Wait only if the scene or the latest PNG is still transitioning.
+        for _ in 0..<12 {
+            try Task.checkCancellation()
+            if inspect(model).layout != nil || !model.hasSession || model.backgrounded { return nil }
+            try await Task.sleep(for:.milliseconds(100))
+        }
+        // A wrong aspect alone cannot distinguish a sideways frame from an
+        // obsolete one. Require a newly captured marker in our own full window.
+        guard UIDevice.current.userInterfaceIdiom == .pad, model.hasSession, !model.backgrounded,
+              let id = model.session?.id, let window = activeWindow, let view = side,
+              let first = model.latestFrame, view == first.metadata.orientation,
+              (0...1.5).contains(-first.metadata.receivedAt.timeIntervalSinceNow),
+              inspect(model).layout == nil else { return nil }
+        let w = first.image.width, h = first.image.height
+        let bounds = window.bounds
+        guard bounds.width > 0, bounds.height > 0, w > 0, h > 0,
+              abs((CGFloat(h)/CGFloat(w))/(bounds.width/bounds.height)-1) < 0.012,
+              PadScreen(width:w,height:h,orientation:view,tablet:true,displayed:view,turn:1) != nil
+              else { return nil }
+        var bits = [true,false,true]
+        for _ in 0..<10 { bits.append(Bool.random()) }
+        bits.append(contentsOf:[false,true,false])
+        let unit = bounds.width/64
+        let mark = UIView(frame:CGRect(x:bounds.midX-8*unit,y:bounds.midY-20,width:16*unit,height:40))
+        mark.isUserInteractionEnabled = false
+        mark.accessibilityElementsHidden = true
+        mark.backgroundColor = .black
+        for i in bits.indices where bits[i] {
+            let bar = UIView(frame:CGRect(x:CGFloat(i)*unit,y:0,width:unit,height:40))
+            bar.backgroundColor = .white
+            mark.addSubview(bar)
+        }
+        window.addSubview(mark)
+        defer { mark.removeFromSuperview() }
+        PadTrace.shared.event(.calibrating)
+        var last = first.metadata.receivedAt
+        let installed = Date()
+        for _ in 0..<30 {
+            try await Task.sleep(for:.milliseconds(100))
+            guard model.session?.id == id, !model.backgrounded, activeWindow === window,
+                  bounds == window.bounds, side == view else { return nil }
+            guard let f = model.latestFrame, f.metadata.receivedAt > last,
+                  f.metadata.receivedAt > installed else { continue }
+            last = f.metadata.receivedAt
+            guard f.metadata.orientation == view, f.image.width == w, f.image.height == h else { return nil }
+            if let turn = PadRaster.correction(f.image,bits:bits),
+               let layout = PadScreen(width:w,height:h,orientation:view,tablet:true,displayed:view,turn:turn) {
+                PadTrace.shared.event(.corrected,detail:String(turn*90))
+                return layout
+            }
+        }
+        PadTrace.shared.event(.unverified)
+        return nil
+    }
+}

 private struct IncomingEvent: Sendable {
     let data: Data
@@ -176,7 +321,9 @@
     private var checking = false
     private var generation = UUID()
     private var device: DeviceSession?
-    private var originalSize = CGSize.zero
+    private var connectionStep = ""
+    private var liveScreen: PadScreen?
+    private var isTablet = false
     @ObservationIgnored private let launcher = PairedLauncher()
     private var failedLaunches = Set<QuickLaunch>()
     private var leftApp = false
@@ -314,7 +461,7 @@
                     if !quietInput {
                         audioReady = false
                         quietInput = true
-                        message = "Try Voice Memos with Skydive closed. If that’s silent too, restart your iPhone."
+                        message = "Try Voice Memos with Skydive closed. If that’s silent too, restart your device."
                     }
                 case .noVideo:
                     stop("Your screen wasn’t sending. Start a new session to retry.", .connectionFailed)
@@ -409,6 +556,7 @@
         }
         activity.end(issue:failureIssue)
         issue = nil
+        PadTrace.shared.event(.stopped,detail:end.rawValue)
         diagnostics.finish(end)
         if let usageAccount { diagnostics.measureEnd(usageAccount) }
         needsUnmute = false
@@ -441,22 +589,33 @@
         message = end == .stopped || end == .hangup ? "" : reason
     }

-    func start(_ model: ProbeModel, _ account: GlideAccount, meter: Task<AccountUsage?,Never>, tappedAt: Double) {
-        guard !active, model.canArmControlDemo, let session = model.session,
-              let frame = model.latestFrame, frame.image.height > frame.image.width else {
-            message = "Connect your iPhone in portrait first."; return
-        }
+    func start(_ model: ProbeModel, _ account: GlideAccount, meter: Task<AccountUsage?,Never>, tappedAt: Double, proof: PadScreen?) {
+        guard !active, model.canArmControlDemo, let session = model.session else {
+            meter.cancel()
+            PadTrace.shared.event(.controlUnavailable)
+            message = "Connect this device and wait for a fresh screen."; return
+        }
+        isTablet = UIDevice.current.userInterfaceIdiom == .pad
+        let check = PadStartup.inspect(model,trace:true,proof:proof)
+        guard let screen = check.layout else {
+            meter.cancel()
+            message = check.message
+            return
+        }
+        liveScreen = screen
+        connectionStep = "Microphone"
+        PadTrace.shared.event(.microphone)
         active = true; message = "Connecting…"; device = session
         frameModel = model
         origin = ProcessInfo.processInfo.systemUptime
         failedInputs = 0; frameTime = .distantPast; lastAction = .distantPast
         failedLaunches.removeAll()
         leftApp = false; checking = false; inputs = 0; receipts.removeAll()
-        originalSize = CGSize(width:frame.image.width,height:frame.image.height)
-        cursor = GlideCursor(width:720,height:2*Int((360*originalSize.height/originalSize.width).rounded()))
+        cursor = GlideCursor(width:screen.wireWidth,height:screen.wireHeight)
         let id = generation
         feedback = NavigationFeedback()
         diagnostics.start(at:origin,tappedAt:tappedAt)
+        diagnostics.screenLayout(screen.label)
         usageAccount = account
         diagnostics.measureStart(meter)
         failure = .connectionFailed
@@ -479,7 +638,13 @@
                 guard await AVAudioApplication.requestRecordPermission() else { throw GlideError("Allow microphone access in Settings.") }
                 try Task.checkCancellation()
                 try await connect(model,account)
-            } catch { if generation == id { stop(error.localizedDescription, failure) } }
+            } catch {
+                if generation == id {
+                    PadTrace.shared.failure(error)
+                    let prefix = connected ? "" : "[" + connectionStep + "] "
+                    stop(prefix + error.localizedDescription, failure)
+                }
+            }
         }
     }

@@ -494,6 +659,8 @@

     private func connect(_ model: ProbeModel, _ account: GlideAccount) async throws {
         try Self.activateAudio()
+        connectionStep = "WebRTC setup"
+        PadTrace.shared.event(.webRTC)
         let config = RTCConfiguration()
         config.sdpSemantics = .unifiedPlan
         _ = Self.ssl
@@ -527,8 +694,12 @@
         try await pc.setLocalDescription(offer)
         for _ in 0..<150 where pc.iceGatheringState != .complete { try await Task.sleep(for:.milliseconds(20)) }
         try Task.checkCancellation()
-        let answer = try await account.answer(pc.localDescription?.sdp ?? offer.sdp,width:cursor.width,height:cursor.height,pairedLaunchAvailable:skydive_launch_available())
+        connectionStep = "AI session"
+        PadTrace.shared.event(.aiRequest)
+        let answer = try await account.answer(pc.localDescription?.sdp ?? offer.sdp,width:cursor.width,height:cursor.height,pairedLaunchAvailable:skydive_launch_available(),tablet:isTablet)
         try Task.checkCancellation()
+        connectionStep = "WebRTC channel"
+        PadTrace.shared.event(.channel)
         try await pc.setRemoteDescription(RTCSessionDescription(type:.answer,sdp:answer))
         for _ in 0..<750 where data.readyState != .open { try await Task.sleep(for:.milliseconds(20)) }
         try Task.checkCancellation()
@@ -538,11 +709,12 @@
         screen.sender.parameters = parameters
         activity.setBackgrounded(leftApp)
         activity.start()
+        PadTrace.shared.event(.connected)
         diagnostics.connected()
         connected = true
         resume(model)
         try Task.checkCancellation()
-        let renderer = SkydiveRenderer(width:cursor.width,height:cursor.height)
+        let renderer = SkydiveRenderer(width:cursor.width,height:cursor.height,turn:liveScreen?.turn ?? 0)
         let (signals,signal) = AsyncStream<Void>.makeStream(bufferingPolicy:.bufferingNewest(1))
         model.liveFrameSignal = signal
         // Also check for disconnection or a stalled stream without new frames.
@@ -561,6 +733,13 @@
             for await _ in signals {
                 guard !Task.isCancelled else { return }
                 let frame = model.latestFrame
+                if let frame, !sameScreen(frame) {
+                    PadTrace.shared.event(.layoutChanged)
+                    diagnostics.layoutChanged()
+                    stop("Screen rotated or resized. Hold still and start a new session.", .setupInterrupted)
+                    return
+                }
+                if let frame, streaming { diagnostics.captured(at:frame.metadata.receivedAt) }
                 let state = GlideControlState.evaluate(
                     sameDevice: device != nil && model.session?.id == device?.id,
                     channelOpen: data.readyState == .open,
@@ -571,7 +750,6 @@
                     let reason: ControlIssue?
                     if quietInput { reason = .silent }
                     else if checking { reason = .safety }
-                    else if let frame, frame.metadata.orientation != .portrait { reason = .orientation }
                     else if !model.inputReady { reason = .touch }
                     else if state == .paused { reason = .screen }
                     else { reason = nil }
@@ -588,7 +766,7 @@
                     return
                 case .paused:
                     // A late frame must not erase the cursor between down and up.
-                    if !model.inputReady || (frame != nil && frame?.metadata.orientation != .portrait) {
+                    if !model.inputReady {
                         cancelContact()
                         if frameTime != .distantPast {
                             transition = UUID()
@@ -613,12 +791,20 @@
                     let pending = feedback.pending
                     let scroll = feedback.vertical ? pending : nil
                     let result = await renderer.prepare(f.image,time:stamp,compareWith:compare ? frameTime : nil,
-                                                        scrollEnded:scroll,tapTarget:feedback.target,reference:frameTime)
+                                                        scrollEnded:scroll,tapTarget:feedback.target,reference:frameTime,
+                                                        preserveReference:feedback.tap && prior <= (pending ?? .distantPast))
                     guard !Task.isCancelled, before == transition, streaming,
                           leftApp == model.backgrounded, stamp > shareAfter,
                           model.inputReady, model.session?.id == device?.id,
                           data.readyState == .open, valid(f), model.latestFrame.map(valid) == true else { continue }
-                    guard !scrollInFlight, pending == feedback.pending, let result, feedback.ready(previous:prior,frame:stamp,switchChanged:result.switchChanged) else { continue }
+                    guard !scrollInFlight, pending == feedback.pending, let result else { continue }
+                    let local = isTablet && result.tapEvidence == "nearTarget" &&
+                        pending.map { stamp.timeIntervalSince($0) >= 0.22 } == true
+                    guard feedback.ready(previous:prior,frame:stamp,switchChanged:result.switchChanged || local) else {
+                        // Do not re-render the same rejected capture on every heartbeat.
+                        processed = stamp
+                        continue
+                    }
                     pacing.rendered(duplicate:result.duplicate)
                     if result.moving {
                         processed = stamp
@@ -637,7 +823,11 @@
                         timeStampNs:Int64(ProcessInfo.processInfo.systemUptime*1e9))
                     source.capturer(capturer,didCapture:rtc)
                     if let lift = feedback.pending {
-                        if feedback.tap { diagnostics.tapFrame(delay:Date().timeIntervalSince(lift)) }
+                        if feedback.tap {
+                            PadTrace.shared.event(.nextFrame,detail:result.tapEvidence ?? "noReference")
+                            diagnostics.tapFrame(delay:Date().timeIntervalSince(lift))
+                            diagnostics.tapEvidence(result.tapEvidence ?? "noReference")
+                        }
                         else { diagnostics.navigationFrame(delay:Date().timeIntervalSince(lift)) }
                         feedback.published(at:ProcessInfo.processInfo.systemUptime)
                     }
@@ -728,9 +918,17 @@
         }
     }

+    private func sameScreen(_ f: RemoteDisplayFrame) -> Bool {
+        guard let layout = liveScreen,
+              layout.matches(f.image.width, f.image.height, f.metadata.orientation) else { return false }
+        // Background views may keep the app's old orientation. Never infer
+        // the other app's orientation from a background scene.
+        if isTablet && !leftApp, let shown = PadStartup.side { return shown == layout.orientation }
+        return true
+    }
+
     private func valid(_ f: RemoteDisplayFrame) -> Bool {
-        f.metadata.orientation == .portrait && f.image.width == Int(originalSize.width) &&
-        f.image.height == Int(originalSize.height) && (0...1.5).contains(-f.metadata.receivedAt.timeIntervalSinceNow)
+        sameScreen(f) && (0...1.5).contains(-f.metadata.receivedAt.timeIntervalSinceNow)
     }

     private func receive(_ bytes: Data, _ model: ProbeModel, arrival: Double) async throws {
@@ -845,6 +1043,10 @@
                 issue = transition != current ? .screenChanged : (!model.inputReady ? .inputUnavailable : .frameTimeout)
                 guard transition == current, streaming, leftApp == model.backgrounded,
                       frameTime > max(lastAction,shareAfter) else { throw GlideError("Screen changed.") }
+                guard let snapshot = model.latestFrame, sameScreen(snapshot) else {
+                    issue = .screenChanged
+                    throw GlideError("Screen orientation or dimensions changed.")
+                }
                 issue = actionKind == .unknown ? .unsupported : .invalidAction
                 let verticalDrag = cursor.isVerticalDrag
                 if kind == "computer.wait" || kind == "computer.sleep" {
@@ -882,8 +1084,9 @@
                         }
                         try Task.checkCancellation()
                         guard transition == current, streaming, leftApp, model.backgrounded, model.inputReady,
-                              model.session?.id == device.id else { throw GlideError("Touch interrupted.") }
-                        try await device.command(CellUseRuntime.nativeCommand(event,width:Int(originalSize.width),height:Int(originalSize.height)))
+                              model.session?.id == device.id, let geometry = liveScreen,
+                              model.latestFrame.map(valid) == true else { throw GlideError("Touch interrupted.") }
+                        try await device.command(geometry.command(event))
                     }
                     try Task.checkCancellation()
                     guard transition == current else { throw GlideError("Touch interrupted.") }
@@ -950,7 +1153,7 @@
                     issue = checking ? .safetyCheck : .inputUnavailable
                     guard !checking, let device, frameTime > lastAction else { throw GlideError("Input unavailable.") }
                     if case let .tap(x,y) = action { tapped = true; tapPoint = CGPoint(x:x,y:y) }
-                    let size = originalSize
+                    guard let geometry = liveScreen else { throw GlideError("Screen unavailable.") }
                     issue = .deliveryFailed
                     if case let .swipe(x,y,endX,endY,_) = action {
                         navigated = true
@@ -972,13 +1175,14 @@
                         model.session?.id == device.id && Date().timeIntervalSince(self.frameTime) < 1.5 &&
                         model.latestFrame.map(self.valid) == true
                     },send:{ event in
-                        try await device.command(CellUseRuntime.nativeCommand(event,width:Int(size.width),height:Int(size.height)))
+                        try await device.command(geometry.command(event))
                     },sleep:{ delay in try await Task.sleep(for:.seconds(delay * pace)) })
                     try Task.checkCancellation()
                     inputs += 1; lastAction = Date()
                 }
                 try Task.checkCancellation()
                 let outcome: GlideReport.Result = unconfirmed ? .deliveryFailed : (inputs > before ? .accepted : .processed)
+                if actionKind == .click { PadTrace.shared.event(.click,detail:outcome.rawValue) }
                 diagnostics.record(actionKind,outcome,since:began,arrival:arrival,scroll:scrollStep,
                                    link:linkPath,pickupMs:pickupMs,serviceMs:serviceMs)
                 if inputs > before && streaming {
@@ -990,6 +1194,7 @@
                     if note == nil {
                         display(SessionNote(.progress,verticalScroll ? "Scrolling…" : "Checking the screen…"))
                     }
+                    if tapped { diagnostics.waitingForTap(at:lastAction) }
                     feedback.began(at:lastAction,vertical:verticalScroll,tap:tapped,target:tapPoint)
                     if navigated { cursor = GlideCursor(width:cursor.width,height:cursor.height) }
                     // Wait for a post-input image before acknowledging a tap or lift. If
@@ -1012,10 +1217,17 @@
                     case .invalidAction: issue = .invalidAction
                     }
                 }
+                let rejection = error as? GlidePointerFailure
+                if rejection != nil {
+                    issue = .invalidAction
+                    cursor = GlideCursor(width:cursor.width,height:cursor.height)
+                }
+                if actionKind == .click { PadTrace.shared.event(.click,detail:rejection?.rawValue ?? issue.rawValue) }
                 diagnostics.record(actionKind,issue,since:began,arrival:arrival,scroll:scrollStep,link:linkPath,pickupMs:pickupMs,serviceMs:serviceMs)
+                if let rejection { diagnostics.declinedPointer(rejection.rawValue) }
                 if launch == nil && streaming && arrival >= acceptingNotesSince && !checking {
                     switch issue {
-                    case .unsupported, .invalidAction: display(SessionNote(.help,"I can’t perform that action on this iPhone."))
+                    case .unsupported, .invalidAction: display(SessionNote(.help,"Unsupported action. Check Usage & history."))
                     case .deliveryFailed, .inputUnavailable: display(SessionNote(.help,"I couldn’t control this screen. Try again."))
                     case .frameTimeout: display(SessionNote(.help,"I couldn’t see an updated screen."))
                     default: break
diff --git a/Examples/CellUseDemo/GlideReconnect.swift b/Examples/CellUseDemo/GlideReconnect.swift
--- a/Examples/CellUseDemo/GlideReconnect.swift
+++ b/Examples/CellUseDemo/GlideReconnect.swift
@@ -24,7 +24,7 @@
         }
         guard !closing else { throw GlideReconnectError.busy }
         // Stop already closed the transport. Keep the idle paired client.
-        if hasSession || connecting || discoveryActive { await stop() }
+        if hasSession || connecting { await stop() }
         try Task.checkCancellation()
         guard startWireGuard() else { throw GlideReconnectError.tunnel }
         try Task.checkCancellation()
@@ -74,9 +74,6 @@
             if requested && readyToStream { continue }
             try await Task.sleep(for:.milliseconds(40))
         }
-        if hasSession, let frame = latestFrame, frame.metadata.orientation != .portrait {
-            throw GlideReconnectError.portrait
-        }
         throw GlideReconnectError.unavailable
     }
 }
diff --git a/Examples/CellUseDemo/PadScreen.swift b/Examples/CellUseDemo/PadScreen.swift
new file mode 100644
--- /dev/null
+++ b/Examples/CellUseDemo/PadScreen.swift
@@ -0,0 +1,87 @@
+import Foundation
+import DeviceHubCore
+import CellUse
+
+// The wire image is in display orientation. DeviceHub expects *native portrait*
+// pixels. The immutable geometry belongs to exactly one live session.
+struct PadScreen: Equatable, Sendable {
+    // width/height describe the upright viewport. Matching and the native
+    // command encoder must continue to use the unmodified PNG extent.
+    let turn: Int
+    var pngWidth: Int { turn == 0 ? width : height }
+    var pngHeight: Int { turn == 0 ? height : width }
+    let width: Int
+    let height: Int
+    // Orientation of displayed content; differs from the physical pose under rotation lock.
+    let orientation: ScreenOrientation
+    let reported: ScreenOrientation
+    let wireWidth: Int
+    let wireHeight: Int
+
+    init?(width rawWidth: Int, height rawHeight: Int, orientation reported: ScreenOrientation, tablet: Bool,
+          displayed: ScreenOrientation? = nil, turn: Int = 0) {
+        guard turn == 0 || (tablet && displayed != nil && (turn == -1 || turn == 1)) else { return nil }
+        self.turn = turn
+        let width = turn == 0 ? rawWidth : rawHeight
+        let height = turn == 0 ? rawHeight : rawWidth
+        let orientation = tablet ? (displayed ?? reported) : reported
+        guard (2...16384).contains(width), (2...16384).contains(height) else { return nil }
+        switch orientation {
+        case .portrait: guard height > width else { return nil }
+        case .portraitUpsideDown: guard tablet && height > width else { return nil }
+        case .landscapeLeft, .landscapeRight: guard tablet && width > height else { return nil }
+        }
+        self.width = width
+        self.height = height
+        self.orientation = orientation
+        self.reported = reported
+        // Preserve the previous portrait pixel budget for repeatable A/B tests.
+        let short = tablet ? min(720, min(width,height)/2*2) : 720
+        let long = 2 * Int((Double(short) * Double(max(width,height)) / Double(min(width,height)) / 2).rounded())
+        guard short >= 2, long <= 4096 else { return nil }
+        wireWidth = width > height ? long : short
+        wireHeight = width > height ? short : long
+    }
+
+    func matches(_ w: Int, _ h: Int, _ rotation: ScreenOrientation) -> Bool {
+        pngWidth == w && pngHeight == h && reported == rotation
+    }
+
+    var label: String {
+        "view \(orientation) · sensor \(reported) · \(pngWidth)×\(pngHeight) → \(wireWidth)×\(wireHeight)" +
+            (turn == 0 ? "" : " · corrected \(turn * 90)°")
+    }
+
+    func point(_ x: Double, _ y: Double) throws -> TargetPixelPoint {
+        guard (0..<1).contains(x), (0..<1).contains(y) else { throw GlidePointerFailure.outsideImage }
+        let native = PixelSize(width:min(width,height), height:max(width,height))
+        let viewport = Viewport(origin: Point2D(x:0,y:0),
+                                size: Size2D(width:Double(width),height:Double(height)))
+        guard let p = RemoteCoordinateMapper.mapInitialTouch(
+            Point2D(x:x*Double(width),y:y*Double(height)), in:viewport,
+            targetPixels:native, orientation:orientation) else { throw GlidePointerFailure.outsideImage }
+        // The encoder divides by its own (extent - 1). Its dimensions come
+        // from the raw device report, even if the UI is rotation-locked.
+        // Re-express the same normalized contact in that exact coordinate space.
+        let encoded = reported.orientedSize(for: PixelSize(width:pngWidth,height:pngHeight))
+        guard encoded != native else { return p }
+        return TargetPixelPoint(
+            x: (p.x / Double(native.width-1)) * Double(encoded.width-1),
+            y: (p.y / Double(native.height-1)) * Double(encoded.height-1))
+    }
+
+    func command(_ event: PhoneInputEvent) throws -> DeviceCommand {
+        switch event {
+        case let .tap(x,y): return .tap(try point(x,y))
+        case let .touch(x,y,phase):
+            let nativePhase: TouchPhase = switch phase {
+            case .began: .began
+            case .moved: .moved
+            case .ended: .ended
+            }
+            return .touch(TouchCommand(contactID:0,point:try point(x,y),phase:nativePhase))
+        case let .character(c): return .keyTap(.character(c),modifiers:[])
+        case .releaseAll: return .releaseAllInput
+        }
+    }
+}
diff --git a/Examples/CellUseDemo/PhoneSetup.swift b/Examples/CellUseDemo/PhoneSetup.swift
--- a/Examples/CellUseDemo/PhoneSetup.swift
+++ b/Examples/CellUseDemo/PhoneSetup.swift
@@ -29,26 +29,26 @@
     private var busy: Bool { [.starting,.pairing,.finding].contains(stage) }
     private var title: String {
         switch stage {
-        case .welcome: returning ? "Reconnect your iPhone" : "Give Skydive control"
+        case .welcome: returning ? "Reconnect your device" : "Give Skydive control"
         case .starting: "Setting up Skydive"
-        case .pair: "Pair this iPhone"
+        case .pair: "Pair this device"
         case .pairing: model.pairingCode != nil ? "Your pairing code" : "Preparing your code"
-        case .choose: "Which iPhone is this?"
-        case .finding: "Checking your iPhone"
+        case .choose: "Which device is this?"
+        case .finding: "Checking your device"
         case .ready: "You’re all set"
         case .failed: "Let’s try again"
         }
     }
     private var detail: String {
         switch stage {
-        case .welcome: return returning ? "Skydive will use your saved pairing. Keep your iPhone unlocked and Wi-Fi on." : "Skydive needs a local connection to see your screen and tap for you. You choose when to share with OpenAI."
-        case .starting: return "Allow the requests from iOS. You may need to enter your iPhone passcode."
+        case .welcome: return returning ? "Skydive will use your saved pairing. Keep your device unlocked and Wi-Fi on." : "Skydive needs a local connection to see your screen and tap for you. You choose when to share with OpenAI."
+        case .starting: return "Allow the requests from iOS. You may need to enter your device passcode."
         case .pair: return "You’ll make a quick visit to Settings. Read the steps first so you know where to go."
         case .pairing:
-            return model.pairingCode == nil ? "Stay here until your six-digit code appears." : "Remember these digits before you switch to Settings. Only enter them on this iPhone."
-        case .choose: return "Choose only the iPhone you’re holding."
-        case .finding: return "Keep Wi-Fi on and hold your phone upright. Skydive is checking the screen and touch controls."
-        case .ready: return "Your iPhone is connected. Screen sharing with OpenAI starts only when you start a live session."
+            return model.pairingCode == nil ? "Stay here until your six-digit code appears." : "Remember these digits before you switch to Settings. Only enter them on this device."
+        case .choose: return "Choose only the device you’re holding."
+        case .finding: return "Keep Wi-Fi on and hold your device steady. Skydive is checking the screen and touch controls."
+        case .ready: return "Your device is connected. Screen sharing with OpenAI starts only when you start a live session."
         case .failed: return issue
         }
     }
@@ -142,7 +142,7 @@
         switch stage {
         case .welcome, .starting:
             VStack(spacing:18) {
-                item("network","Local network","Tap Allow so Skydive can find this iPhone.")
+                item("network","Local network","Tap Allow so Skydive can find this device.")
                 item("shield","WireGuard","Import the profile once. Turn on SkyDive in WireGuard, then return here. Switch it off after use.")
                 if stage == .welcome { WireGuardExport() }
             }.card()
@@ -154,7 +154,7 @@
             }
             VStack(spacing:18) {
                 item("1.circle.fill","Open Settings","Go to Privacy & Security → Developer Mode.")
-                item("2.circle.fill","Tap Pair with Skydive","If asked, enter your iPhone passcode first.")
+                item("2.circle.fill","Tap Pair with Skydive","If asked, enter your device passcode first.")
                 item("3.circle.fill","Enter Skydive’s six digits","Return to Skydive after pairing. If you forget the code, switch back here to read it again.")
             }.card()
             if stage == .pairing && model.pairingCode != nil {
@@ -174,7 +174,7 @@
             }
         case .ready:
             VStack(spacing:16) {
-                item("checkmark.circle.fill","Screen connected","Skydive can see this iPhone locally.")
+                item("checkmark.circle.fill","Screen connected","Skydive can see this device locally.")
                 item("hand.tap.fill","Touch controls ready","Return to Skydive during a live session to stop it.")
             }.card()
         default: EmptyView()
@@ -221,7 +221,7 @@
         openSettings = false
         retryPair = false
         work = Task {
-            if model.hasSession || model.agentRun != nil || model.initialized { await model.stop() }
+            if model.hasSession || model.agentRun != nil { await model.stop() }
             guard !Task.isCancelled else { return }
             guard model.startWireGuard() else {
                 fail("Enable the exported SkyDive tunnel in WireGuard. Close any other local relay using port 51820 and retry.")
@@ -278,7 +278,7 @@
         }
         if model.hasSession || model.connecting { await model.stop() }
         guard !Task.isCancelled else { return }
-        explain("Skydive couldn’t reach this iPhone. Keep Wi-Fi on, unlock your phone and check Local Network in Skydive’s settings.",settings:true)
+        explain("Skydive couldn’t reach this device. Keep Wi-Fi on, unlock your device and check Local Network in Skydive’s settings.",settings:true)
     }

     private func fail(_ text:String,settings:Bool = false,pair:Bool = false) {
@@ -289,14 +289,14 @@
         switch model.lastFailure {
         case .localNetworkDenied: fail("Turn on Local Network for Skydive, then come back and try again.",settings:true)
         case .developerModeDisabled: fail("Open Settings → Privacy & Security → Developer Mode. Turn it on and follow the restart instructions.")
-        case .deviceLocked: fail("Unlock this iPhone and try again.")
+        case .deviceLocked: fail("Unlock this device and try again.")
         case .deviceBusy: fail("End any other phone control session, then try again.")
         case .developerImageUnavailable,.developerImageIncompatible:
             fail("Prepare developer services for this iOS version using a computer, then retry.")
         case .needsPairing,.pairingTimedOut,.pairingRejected,.incorrectPairingCode,.corruptPairingRecord,.peerAuthenticationFailed:
             fail("Start pairing again. Select Skydive in Developer Mode and enter the latest code.",pair:true)
-        case .decoderFailed,.mediaStalled: fail("Hold this iPhone upright, unlock it and try again.")
-        default: fail(fallback,settings:settings,pair:pair)
+        case .decoderFailed,.mediaStalled: fail("Check rotation lock, unlock this device and try again.")
+        default: fail(fallback + "\n\n[diag] route: \(model.routeMessage) | discovery: \(model.discoveryMessage) | devices: \(model.devices.count) reachable: \(model.devices.filter { $0.reachability == .reachable }.count) | failure: \(String(describing: model.lastFailure))",settings:settings,pair:pair)
         }
     }
 }
diff --git a/Examples/CellUseDemo/ProbeModel.swift b/Examples/CellUseDemo/ProbeModel.swift
--- a/Examples/CellUseDemo/ProbeModel.swift
+++ b/Examples/CellUseDemo/ProbeModel.swift
@@ -29,7 +29,7 @@
     private(set) var pairedNow = false
     private(set) var justPairedDevice: DeviceSummary?
     var phoneReady: Bool {
-        canArmControlDemo && latestFrame?.metadata.orientation == .portrait && latestFrame != nil
+        canArmControlDemo && latestFrame != nil
     }
     private(set) var evidence = ProbeEvidence()
     private(set) var devices: [DeviceSummary] = []
diff --git a/Examples/CellUseDemo/SkydiveRenderer.swift b/Examples/CellUseDemo/SkydiveRenderer.swift
--- a/Examples/CellUseDemo/SkydiveRenderer.swift
+++ b/Examples/CellUseDemo/SkydiveRenderer.swift
@@ -27,6 +27,48 @@
     var moving = false
     var settleLimitReached = false
     var switchChanged = false
+    var tapEvidence: String?
+}
+
+// Use exactly the same rotation for the foreground check and live video.
+// A fixed horizontal strip tests which way an unexpected PNG is turned.
+enum PadRaster {
+    static func draw(_ image: CGImage, in c: CGContext, width: Int, height: Int, turn: Int) {
+        if turn == 0 {
+            c.draw(image,in:CGRect(x:0,y:0,width:width,height:height))
+            return
+        }
+        c.saveGState()
+        c.translateBy(x:CGFloat(width)/2,y:CGFloat(height)/2)
+        c.rotate(by:CGFloat(turn) * .pi / 2)
+        c.draw(image,in:CGRect(x:-CGFloat(height)/2,y:-CGFloat(width)/2,
+                               width:CGFloat(height),height:CGFloat(width)))
+        c.restoreGState()
+    }
+
+    // Only inspect the center line. White on the left and black on the right
+    // distinguish the two turns. The random middle ties this to the current run.
+    static func correction(_ image: CGImage, bits: [Bool]) -> Int? {
+        guard bits.count == 16, bits.first == true, bits.last == false else { return nil }
+        let w = 512, h = 64
+        guard let c = CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w,
+                                space:CGColorSpaceCreateDeviceGray(),bitmapInfo:CGImageAlphaInfo.none.rawValue),
+              let pixels = c.data?.assumingMemoryBound(to:UInt8.self) else { return nil }
+        c.interpolationQuality = .none
+        draw(image,in:c,width:w,height:h,turn:1)
+        c.flush()
+        var samples = [Bool]()
+        for i in 0..<16 {
+            let x = 196 + i*8
+            var sum = 0
+            for dx in -1...1 { sum += Int(pixels[(h/2)*w+x+dx]) }
+            guard sum < 3*65 || sum > 3*190 else { return nil }
+            samples.append(sum > 3*190)
+        }
+        if samples == bits { return 1 }
+        if samples.elementsEqual(bits.reversed()) { return -1 }
+        return nil
+    }
 }

 actor SkydiveRenderer {
@@ -36,7 +78,9 @@
     private let width: Int
     private let height: Int

-    init(width:Int,height:Int) {
+    private let turn: Int
+    init(width:Int,height:Int,turn:Int = 0) {
+        self.turn = turn
         self.width = width
         self.height = height
     }
@@ -72,8 +116,39 @@
         return samples > 0 && abs(gained-lost)*10 > samples
     }

+    // Sample RGB deltas against the last submitted image. A localized change
+    // indicates visual activity only, never that the desired task succeeded.
+    private func compareTap(_ p: CGPoint, base: UnsafeRawPointer, stride: Int) -> String? {
+        guard let previous, CVPixelBufferGetBytesPerRow(previous) == stride,
+              CVPixelBufferLockBaseAddress(previous,.readOnly) == kCVReturnSuccess else { return nil }
+        defer { CVPixelBufferUnlockBaseAddress(previous,.readOnly) }
+        guard let old = CVPixelBufferGetBaseAddress(previous) else { return nil }
+        let cx = Int(p.x * Double(width)), cy = Int(p.y * Double(height))
+        let step = max(1,min(width,height)/150)
+        let radius = max(2, min(width,height)/16)
+        var near = 0, away = 0
+        for y in Swift.stride(from:height/20,to:height-height/24,by:step) {
+            for x in Swift.stride(from:0,to:width,by:step) {
+                let offset = y*stride + x*4
+                for c in 0..<3 {
+                    let a = Int(base.load(fromByteOffset:offset+c,as:UInt8.self))
+                    let b = Int(old.load(fromByteOffset:offset+c,as:UInt8.self))
+                    if abs(a-b) > 32 {
+                        if abs(x-cx) <= radius && abs(y-cy) <= radius { near += 1 }
+                        else { away += 1 }
+                        break
+                    }
+                }
+            }
+        }
+        if near >= 18 && away <= 4 { return "nearTarget" }
+        if near + away < 4 { return "noSampledChange" }
+        return near < 4 ? "otherArea" : "mixedChange"
+    }
+
     func prepare(_ image:CGImage, time:Date, compareWith:Date?, scrollEnded:Date? = nil,
-                 tapTarget: CGPoint? = nil, reference: Date? = nil) -> PreparedScreen? {
+                 tapTarget: CGPoint? = nil, reference: Date? = nil,
+                 preserveReference: Bool = false) -> PreparedScreen? {
         guard !Task.isCancelled else { return nil }
         if pool == nil {
             let format: [CFString:Any] = [
@@ -95,7 +170,7 @@
                 space:CGColorSpaceCreateDeviceRGB(),
                 bitmapInfo:CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue) else { return nil }
         context.setBlendMode(.copy)
-        context.draw(image,in:CGRect(x:0,y:0,width:width,height:height))
+        PadRaster.draw(image,in:context,width:width,height:height,turn:turn)
         context.flush()
         // Compare two distinct post-action captures. A short minimum gap
         // avoids treating a burst of identical decoder output as settled.
@@ -155,8 +230,15 @@
             }
         }
         let changed = tapTarget.map { reference == previousTime && changedSwitch(at:$0,base:base,stride:stride) } ?? false
-        previous = pixel
-        previousTime = time
-        return PreparedScreen(buffer:pixel,duplicate:false,settleLimitReached:scrollEnded != nil,switchChanged:changed)
-    }
-}
+        let evidence = tapTarget.flatMap { target -> String? in
+            guard reference == previousTime else { return nil }
+            return compareTap(target,base:base,stride:stride)
+        }
+        if !preserveReference || changed {
+            previous = pixel
+            previousTime = time
+        }
+        return PreparedScreen(buffer:pixel,duplicate:false,settleLimitReached:scrollEnded != nil,
+                              switchChanged:changed,tapEvidence:evidence)
+    }
+}
diff --git a/Patches/devicehub-media-diagnostics.patch b/Patches/devicehub-media-diagnostics.patch
--- a/Patches/devicehub-media-diagnostics.patch
+++ b/Patches/devicehub-media-diagnostics.patch
@@ -1025,3 +1025,28 @@
  
          var firstFailure = teardownFailure
          if let handle {
+diff --git a/Packages/DeviceHubKit/Sources/DeviceHubTransport/RemoteSessionOperation.swift b/Packages/DeviceHubKit/Sources/DeviceHubTransport/RemoteSessionOperation.swift
+--- a/Packages/DeviceHubKit/Sources/DeviceHubTransport/RemoteSessionOperation.swift
++++ b/Packages/DeviceHubKit/Sources/DeviceHubTransport/RemoteSessionOperation.swift
+@@ -290,10 +290,17 @@
+ 
+         case let .screenshot(screenshot):
+             let image = try decode(screenshot)
+-            let orientation: ScreenOrientation =
+-                screenshot.pixelSize.height >= screenshot.pixelSize.width
+-                    ? .portrait
+-                    : .landscapeLeft
++            let orientation: ScreenOrientation
++            if let geometry = displayGeometry {
++                guard geometry.orientation.orientedSize(for: geometry.pixelSize) == screenshot.pixelSize else {
++                    throw DeviceHubError.decoderFailed
++                }
++                orientation = geometry.orientation
++            } else if didEmitHIDReadiness {
++                throw DeviceHubError.decoderFailed
++            } else {
++                orientation = screenshot.pixelSize.height >= screenshot.pixelSize.width ? .portrait : .landscapeLeft
++            }
+             let metadata = ScreenshotMetadata(
+                 generation: generation,
+                 receivedAt: now(),
diff --git a/project.yml b/project.yml
--- a/project.yml
+++ b/project.yml
@@ -64,7 +64,7 @@
         PRODUCT_BUNDLE_IDENTIFIER: $(PROBE_BUNDLE_ID).activity
         DEVELOPMENT_TEAM: $(PROBE_TEAM)
         CODE_SIGN_STYLE: Automatic
-        TARGETED_DEVICE_FAMILY: "1"
+        TARGETED_DEVICE_FAMILY: "1,2"
         APPLICATION_EXTENSION_API_ONLY: YES
         SKIP_INSTALL: YES
   CellUseDemo:
@@ -124,7 +124,7 @@
         PRODUCT_BUNDLE_IDENTIFIER: $(PROBE_BUNDLE_ID)
         DEVELOPMENT_TEAM: $(PROBE_TEAM)
         CODE_SIGN_STYLE: Automatic
-        TARGETED_DEVICE_FAMILY: "1"
+        TARGETED_DEVICE_FAMILY: "1,2"
         SUPPORTS_MACCATALYST: NO
 schemes:
   CellUseDemo:
diff --git a/Scripts/build-glide-pairing.sh b/Scripts/build-glide-pairing.sh
--- a/Scripts/build-glide-pairing.sh
+++ b/Scripts/build-glide-pairing.sh
@@ -98,5 +98,6 @@
 p.write_text(s)
 PY
 python3 ../../Scripts/enable-quick-launch.py
+python3 ../../Scripts/pad-native.py
 bash Scripts/build-protocol-xcframework.sh
 rsync -a Rust/Artifacts/DeviceHubFFI.xcframework/ ../devicehub/Rust/Artifacts/DeviceHubFFI.xcframework/
diff --git a/Scripts/build-macos.sh b/Scripts/build-macos.sh
--- a/Scripts/build-macos.sh
+++ b/Scripts/build-macos.sh
@@ -13,6 +13,8 @@
 xcodebuild -version | grep -E '^Xcode 27(\.|$)' >/dev/null || { echo 'Select Xcode 27 with xcode-select.' >&2; exit 1; }
 python3 Scripts/test-bootstrap.py
 python3 Scripts/bootstrap.py
+python3 Scripts/test-pad.py
+bash Scripts/test-renderer.sh
 export RUSTUP_TOOLCHAIN=1.95.0
 rustup toolchain install "$RUSTUP_TOOLCHAIN" --profile minimal
 rustup target add --toolchain "$RUSTUP_TOOLCHAIN" aarch64-apple-ios aarch64-apple-ios-sim
diff --git a/Scripts/pad-native.py b/Scripts/pad-native.py
new file mode 100644
--- /dev/null
+++ b/Scripts/pad-native.py
@@ -0,0 +1,85 @@
+""" + '"""' + r"""Run in the disposable .build/glide-pairing tree after enable-quick-launch.py.""" + '"""' + r"""
+from pathlib import Path
+
+path = Path('Rust/DeviceHubFFI/src/protocol.rs')
+src = path.read_text(encoding='utf-8')
+def change(before, after):
+    global src
+    if src.count(before) != 1:
+        raise RuntimeError('Unexpected DeviceHub source: ' + before[:68])
+    src = src.replace(before, after)
+
+# A non-live screenshot keeps the original path. In live mode publish the
+# geometry immediately BEFORE the PNG so Swift cannot have a one-frame lag.
+change('''    let screenshot = stage(
+        SCREENSHOT_TIMEOUT,''','''    let (bytes, dimensions) = read_pad_png(screenshot_client).await?;
+    emitter.screenshot(bytes, dimensions)?;
+    Ok(dimensions)
+}
+
+async fn read_pad_png(
+    screenshot_client: &mut ScreenCaptureServiceClient<Box<dyn idevice::ReadWrite>>,
+) -> Result<(Vec<u8>, crate::png::PngDimensions), PublicFailure> {
+    let screenshot = stage(
+        SCREENSHOT_TIMEOUT,''')
+change('''    emitter.screenshot(screenshot, dimensions)?;
+    Ok(dimensions)''','''    Ok((screenshot, dimensions))''')
+
+change('''    let initial_orientation = stage(INPUT_TIMEOUT, orientation_state_failed(),
+        orientation.current_orientation()).await?;''','''    let mut last_png_orientation: Option<DhOrientation> = None;''')
+a = src.index("    let result = 'probe: loop {")
+b = src.index('        tokio::pin!(capture);',a)
+src = src[:a] + """ + '"""' + r"""    let result = 'probe: loop {
+        let delay = last_png_orientation.is_some();
+        let capture = async {
+            // Awaiting PNG never monopolizes input delivery.
+            if delay { tokio::time::sleep(Duration::from_millis(65)).await; }
+            match read_pad_png(&mut screen).await {
+                Ok(frame) => Ok(frame),
+                Err(_) => {
+                    screen = open_screenshot_service(readiness, adapter, handshake).await?;
+                    read_pad_png(&mut screen).await
+                }
+            }
+        };
+""" + '"""' + r""" + src[b:]
+# Never feed a tap based on an earlier rotation into a new contact.
+change('''                    if let Err(failure) = handle_control_command(command, None, 0,''','''                    if matches!(&command, ControlCommand::Touch(TouchIntent::Tap { .. } | TouchIntent::Down { .. })) {
+                        let current = match stage(INPUT_TIMEOUT, orientation_state_failed(),
+                            orientation.current_orientation()).await {
+                            Ok(state) => effective_orientation(&state.orientation, &state.non_flat_orientation),
+                            Err(failure) => break 'probe Err(failure),
+                        };
+                        match current {
+                            Ok(side) if Some(side) == last_png_orientation => {}
+                            _ => break 'probe Err(unsupported_orientation()),
+                        }
+                    }
+                    if let Err(failure) = handle_control_command(command, None, 0,''')
+change(""" + '"""' + r"""                    if let Err(failure) = outcome { break 'probe Err(failure); }
+                    break;""" + '"""' + r""",""" + '"""' + r"""                    let (bytes, dimensions) = match outcome {
+                        Ok(pair) => pair,
+                        Err(failure) => break 'probe Err(failure),
+                    };
+                    let publish = async {
+                        let state = stage(INPUT_TIMEOUT, orientation_state_failed(),
+                            orientation.current_orientation()).await?;
+                        let side = effective_orientation(&state.orientation, &state.non_flat_orientation)?;
+                        let mut geometry = DhDisplayGeometry {
+                            pixel_width: dimensions.width, pixel_height: dimensions.height,
+                            orientation: DhOrientation::Unknown as u32,
+                            non_flat_orientation: DhOrientation::Unknown as u32,
+                            orientation_locked: 0, reserved: [0; 7],
+                        };
+                        update_geometry_orientation(&mut geometry, &state)?;
+                        emitter.display_geometry(geometry)?;
+                        emitter.screenshot(bytes, dimensions)?;
+                        emitter.phase(DhConnectionPhase::Ready, DhSessionState::Connected)?;
+                        Ok::<DhOrientation, PublicFailure>(side)
+                    };
+                    match publish.await {
+                        Ok(side) => last_png_orientation = Some(side),
+                        Err(failure) => break 'probe Err(failure),
+                    }
+                    break;""" + '"""' + r""")
+path.write_bytes(src.encode('utf-8'))
diff --git a/Scripts/PadChecks.swift b/Scripts/PadChecks.swift
new file mode 100644
--- /dev/null
+++ b/Scripts/PadChecks.swift
@@ -0,0 +1,113 @@
+struct GlideError: Error { init(_ message: String) {} }
+
+@main struct PadChecks {
+    static func main() throws {
+        let sides: [(ScreenOrientation, Bool, Double, Double)] = [
+            (.portrait,false,0.2,0.3), (.portraitUpsideDown,false,0.8,0.7),
+            (.landscapeLeft,true,0.7,0.2), (.landscapeRight,true,0.3,0.8)
+        ]
+        var checked = 0
+        for (side,wide,ex,ey) in sides {
+            let w = wide ? 2752 : 2064, h = wide ? 2064 : 2752
+            let s = PadScreen(width:w,height:h,orientation:side,tablet:true)!
+            precondition(s.wireWidth == (wide ? 960 : 720) && s.wireHeight == (wide ? 720 : 960))
+            precondition(s.matches(w,h,side) && !s.matches(h,w,side))
+            for other in ScreenOrientation.allCases where other != side { precondition(!s.matches(w,h,other)) }
+            precondition(PadScreen(width:h,height:w,orientation:side,tablet:true) == nil)
+            let target = try s.point(0.2,0.3)
+            precondition(abs(target.x-ex*2063)<0.001 && abs(target.y-ey*2751)<0.001)
+            for i in 0..<11 {
+                for j in 0..<11 {
+                    let x = Double(i)*0.09999, y = Double(j)*0.09999
+                    let p = try s.point(x,y)
+                    let u = p.x/2063, v = p.y/2751
+                    let back:(Double,Double) = switch side {
+                    case .portrait: (u,v)
+                    case .portraitUpsideDown: (1-u,1-v)
+                    case .landscapeLeft: (v,1-u)
+                    case .landscapeRight: (1-v,u)
+                    }
+                    precondition(abs(back.0-x)<0.00001 && abs(back.1-y)<0.00001)
+                    guard case .tap(p) = try s.command(.tap(x:x,y:y)),
+                          case let .touch(contact) = try s.command(.touch(x:x,y:y,phase:.moved)),
+                          contact.point == p, contact.phase == .moved else { fatalError() }
+                    checked += 1
+                }
+            }
+            for x in [Double.nan, -1, 1, Double.infinity] {
+                do { _ = try s.point(x,0.1); fatalError("Bad axis accepted") } catch GlidePointerFailure.outsideImage {}
+            }
+            let release = try s.command(.releaseAll)
+            precondition(release == .releaseAllInput)
+        }
+        precondition(PadScreen(width:2752,height:2064,orientation:.landscapeLeft,tablet:false) == nil)
+        precondition(PadScreen(width:1206,height:2622,orientation:.portrait,tablet:false)?.wireWidth == 720)
+        // All UI vs sensor combinations, including opposite axes. Reproduce
+        // the native encoder denominator, not the displayed PNG dimensions.
+        var poseChecks = 0
+        for (view,wide,ex,ey) in sides {
+            let w = wide ? 2752 : 2064, h = wide ? 2064 : 2752
+            for sensor in ScreenOrientation.allCases {
+                let s = PadScreen(width:w,height:h,orientation:sensor,tablet:true,displayed:view)!
+                let extent = sensor.orientedSize(for:PixelSize(width:w,height:h))
+                let p = try s.point(0.2,0.3)
+                precondition(abs(p.x / Double(extent.width-1) - ex) < 0.00001)
+                precondition(abs(p.y / Double(extent.height-1) - ey) < 0.00001)
+                precondition(s.matches(w,h,sensor) && !s.matches(h,w,sensor))
+                precondition(PadScreen(width:h,height:w,orientation:sensor,tablet:true,displayed:view) == nil)
+                for next in ScreenOrientation.allCases where next != sensor { precondition(!s.matches(w,h,next)) }
+                poseChecks += 1
+            }
+        }
+        precondition(poseChecks == 16)
+        print("PASS: 16 combinations of window and device rotation")
+        // Reproduce both failed axes on the 13-inch iPad. Rotate the image
+        // once, then compare touch fractions in the original encoder extent.
+        for (view,wide,ex,ey) in sides {
+            let w = wide ? 2064 : 2752, h = wide ? 2752 : 2064
+            let rawExtent = view.orientedSize(for:PixelSize(width:w,height:h))
+            for turn in [-1,1] {
+                let s = PadScreen(width:w,height:h,orientation:view,tablet:true,displayed:view,turn:turn)!
+                precondition(s.matches(w,h,view) && !s.matches(h,w,view))
+                precondition(s.wireWidth == (wide ? 960 : 720) && s.wireHeight == (wide ? 720 : 960))
+                let p = try s.point(0.2,0.3)
+                precondition(abs(p.x / Double(rawExtent.width-1) - ex) < 0.00001)
+                precondition(abs(p.y / Double(rawExtent.height-1) - ey) < 0.00001)
+                precondition(PadScreen(width:h,height:w,orientation:view,tablet:true,displayed:view,turn:turn) == nil)
+                precondition(PadScreen(width:w,height:h,orientation:view,tablet:false,displayed:view,turn:turn) == nil)
+            }
+            precondition(PadScreen(width:w,height:h,orientation:view,tablet:true,displayed:view,turn:2) == nil)
+        }
+        print("PASS: iPad corrected captures and native touch normalization")
+        var cursor = GlideCursor(width:720,height:960)
+        let samples: [(String,GlidePointerFailure)] = [
+            (#"{}"#,.missingPoint),
+            (#"{"x":1,"y":960}"#,.outsideImage),
+            (#"{"x":1,"y":0}"#,.edgeBand),
+            (#"{"x":1,"y":913}"#,.edgeBand),
+            (#"{"x":"x","y":201}"#,.malformedAxis),
+            (#"{"x":5,"y":222,"button":"right"}"#,.unsupportedButton),
+            (#"{"x":5,"y":222,"count":2}"#,.multipleClicks),
+            (#"{"x":5,"y":222,"modifiers":["shift"]}"#,.modifiers)
+        ]
+        for (raw,reason) in samples {
+            var d = try JSONSerialization.jsonObject(with:Data(raw.utf8)) as! [String:Any]
+            d["type"] = "computer.click"
+            do { _ = try cursor.decode(d); fatalError("Invalid input accepted") }
+            catch let e as GlidePointerFailure { precondition(e == reason) }
+        }
+        _ = try cursor.decode(["type":"computer.move","x":180.0,"y":480.0])
+        let tap = try cursor.decode(["type":"computer.click"])
+        precondition(tap == .tap(x:0.25,y:0.5))
+        var feedback = NavigationFeedback()
+        let t = Date()
+        feedback.began(at:t,tap:true,target:CGPoint(x:0.5,y:0.5))
+        precondition(!feedback.accepts(arrival:10,kind:"computer.click"))
+        precondition(!feedback.ready(previous:t-1,frame:t+0.4))
+        precondition(feedback.ready(previous:t+0.1,frame:t+0.4))
+        feedback.published(at:11)
+        precondition(!feedback.accepts(arrival:10,kind:"computer.click"))
+        precondition(feedback.accepts(arrival:12,kind:"computer.click"))
+        print("PASS: \(checked) round trips, four orientations, click validation, gestures and stale input")
+    }
+}
diff --git a/Scripts/test-diagnostics.sh b/Scripts/test-diagnostics.sh
--- a/Scripts/test-diagnostics.sh
+++ b/Scripts/test-diagnostics.sh
@@ -100,6 +100,23 @@
         precondition(timed.link?.blocksRepeat == false && timed.link?.needsVerification == true)
         precondition(!GlideReport.LinkPath.launchExpired.blocksRepeat)
         precondition(GlideReport.LinkPath.serviceUnavailable.blocksRepeat && GlideReport.LinkPath.launchRejected.blocksRepeat)
+
+        d.screenLayout("landscapeLeft · 2752×2064 → 960×720")
+        d.record(.click,.accepted,since:now)
+        let started = Date()
+        d.waitingForTap(at:started)
+        d.captured(at:started + 0.25)
+        d.captured(at:started + 0.25)
+        d.captured(at:started + 0.50)
+        d.tapFrame(delay:0.75)
+        d.tapEvidence("noSampledChange")
+        d.record(.click,.invalidAction,since:now)
+        d.declinedPointer("multipleClicks")
+        d.layoutChanged()
+        d.finish(.stopped)
+        let summary = d.load()!.testSummary
+        precondition(summary.contains("250 750 noSampledChange") && summary.contains("multipleClicks") && summary.contains("observed=2"))
+        print(summary)
         try d.delete()
         precondition(d.history().isEmpty)
         precondition(d.load() == nil)
diff --git a/Scripts/test-pad.py b/Scripts/test-pad.py
new file mode 100644
--- /dev/null
+++ b/Scripts/test-pad.py
@@ -0,0 +1,30 @@
+""" + '"""' + r"""Exercise the actual production transforms and parser without a device.""" + '"""' + r"""
+from pathlib import Path
+import subprocess, sys, tempfile
+project = Path(__file__).resolve().parents[1]
+hub = project/'.build/devicehub'
+if len(sys.argv) == 3 and sys.argv[1] == '--emit-fixture':
+    hub = Path(sys.argv[2])
+core = hub/'Packages/DeviceHubKit/Sources/DeviceHubCore'
+app = project/'Examples/CellUseDemo'
+def src(p):
+    return p.read_text(encoding='utf-8').replace('import DeviceHubCore\n','').replace('import CellUse\n','')
+sources = [
+    src(core/'RemoteGeometry.swift'),
+    src(core/'RemoteCommands.swift').split('/// A command tagged')[0],
+    src(project/'Sources/CellUse/PhoneAgent.swift'),
+    src(project/'Sources/CellUse/PhoneInputDelivery.swift'),
+    src(app/'GlideCommands.swift'),
+    src(app/'PadScreen.swift'),
+    src(project/'Scripts/PadChecks.swift'),
+]
+code = '\n'.join(sources)
+if len(sys.argv) == 3:
+    print(code)
+else:
+    with tempfile.TemporaryDirectory() as tmp:
+        path = Path(tmp)/'Check.swift'
+        path.write_text(code,encoding='utf-8')
+        target = Path(tmp)/'check'
+        subprocess.run(['swiftc','-parse-as-library','-swift-version','6',path,'-o',target],check=True)
+        subprocess.run([target],check=True)
diff --git a/Scripts/test-renderer.sh b/Scripts/test-renderer.sh
--- a/Scripts/test-renderer.sh
+++ b/Scripts/test-renderer.sh
@@ -33,6 +33,32 @@
         return c.makeImage()!
     }
     static func main() async {
+        let code = [true,false,true,false,false,true,true,true,false,true,true,false,true,false,true,false]
+        for (w,h) in [(768,1024),(1024,768)] {
+            func canvas(_ width:Int, _ height:Int) -> CGContext {
+                CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:width,
+                          space:CGColorSpaceCreateDeviceGray(),bitmapInfo:CGImageAlphaInfo.none.rawValue)!
+            }
+            let canvas0 = canvas(w,h)
+            canvas0.setFillColor(gray:0.5,alpha:1)
+            canvas0.fill(CGRect(x:0,y:0,width:w,height:h))
+            for i in code.indices {
+                canvas0.setFillColor(gray:code[i] ? 1 : 0,alpha:1)
+                canvas0.fill(CGRect(x:w/2+(i-8)*(w/64),y:h/2-20,width:w/64,height:40))
+            }
+            let upright = canvas0.makeImage()!
+            precondition(PadRaster.correction(upright,bits:code) == nil)
+            for t in [-1,1] {
+                let raw = canvas(h,w)
+                PadRaster.draw(upright,in:raw,width:h,height:w,turn:t)
+                let image = raw.makeImage()!
+                precondition(PadRaster.correction(image,bits:code) == -t)
+                var other = code
+                other[6].toggle()
+                precondition(PadRaster.correction(image,bits:other) == nil)
+            }
+        }
+        print("PASS: both PNG quarter turns, both axes and wrong or absent marker")
         let renderer = SkydiveRenderer(width:64,height:128)
         let t = Date()
         var pacing = ScreenPacing()
@@ -74,6 +100,8 @@
         precondition(toggle?.switchChanged == true)
         let unchanged = await renderer.prepare(picture(false,green:true),time:tick+0.4,compareWith:nil,tapTarget:point,reference:tick+0.2)
         precondition(unchanged?.switchChanged == false)
+        precondition(unchanged?.tapEvidence == "noSampledChange")
+        precondition(toggle?.tapEvidence != "noSampledChange")
         let shifted = await renderer.prepare(picture(false,row:20),time:tick+0.6,compareWith:nil,tapTarget:point,reference:tick+0.4)
         precondition(shifted?.switchChanged == false)
         let unrelated = await renderer.prepare(picture(false,row:20,green:true),time:tick+0.8,compareWith:nil,tapTarget:CGPoint(x:0.88,y:0.3),reference:tick+0.6)
"""

def apply(root):
    if not (root / "project.yml").is_file():
        raise SystemExit("Expected a pristine Skydive source tree, not the build wrapper.")
    def matches(which):
        bad = []
        for name, hashes in FILES.items():
            file = root / name
            if file.is_symlink() or root not in file.resolve().parents:
                raise SystemExit("Unexpected path: " + name)
            digest = hashlib.sha256(file.read_bytes()).hexdigest() if file.is_file() else None
            if digest != hashes[which]:
                bad.append(name)
        return bad

    if not matches(1):
        print("iPad 80 already applied and verified.")
        return
    different = matches(0)
    if different:
        raise SystemExit("Unrecognized source; no changes made. Use clean " + UPSTREAM +
                         " with LF line endings. Check: " + ", ".join(different))
    def git_apply(*args):
        subprocess.run(["git", "apply", "--whitespace=nowarn", *args, "-"],
                       cwd=root, input=PATCH.encode("utf-8"),check=True)
    git_apply("--check")
    git_apply()
    bad = matches(1)
    if bad:
        raise SystemExit("Output verification failed: " + ", ".join(bad))
    print("Skydive iPad build 80 verified: %d source files. Run bash Scripts/build-macos.sh." % len(FILES))

if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("Usage: python3 patch_free_account.py upstream")
    apply(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve())

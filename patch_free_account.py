#!/usr/bin/env python3
"""Adapt PR #14 (already tunnel-free) for free signing + iPad."""
import pathlib, sys
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else ".")
def edit(rel, old, new):
    f=root/rel; t=f.read_text()
    assert old in t, rel
    f.write_text(t.replace(old,new)); print("patched",rel)
edit("Config/Project.xcconfig","PROBE_BUNDLE_ID = com.raynan.celluse","PROBE_BUNDLE_ID = com.moabd58.skydive")
edit("project.yml",'TARGETED_DEVICE_FAMILY: "1"','TARGETED_DEVICE_FAMILY: "1,2"')
edit("Examples/CellUseDemo/PhoneSetup.swift",
     "default: fail(fallback,settings:settings,pair:pair)",
     'default: fail(fallback + "\\n\\n[diag] route: \\(model.routeMessage) | discovery: \\(model.discoveryMessage) | devices: \\(model.devices.count) reachable: \\(model.devices.filter { $0.reachability == .reachable }.count) | failure: \\(String(describing: model.lastFailure))",settings:settings,pair:pair)')
edit("Examples/CellUseDemo/GlideHome.swift",
     'default: problem = "Skydive couldn’t reach this iPhone. Check Wi-Fi and tap Start to retry."',
     'default: problem = "Skydive couldn’t reach this iPhone. [diag] route: \\(model.routeMessage) | discovery: \\(model.discoveryMessage) | devices: \\(model.devices.count) reachable: \\(model.devices.filter { $0.reachability == .reachable }.count) | failure: \\(String(describing: model.lastFailure)) | error: \\(String(describing: error))"')
# Do not destroy verified discovery/relay state before connecting:
# stop() clears Bonjour matches and kills the em_proxy relay, and
# re-discovery/re-verification does not reliably complete on iPad.
edit("Examples/CellUseDemo/GlideReconnect.swift",
     "if hasSession || connecting || discoveryActive { await stop() }",
     "if hasSession || connecting { await stop() }")
edit("Examples/CellUseDemo/PhoneSetup.swift",
     "if model.hasSession || model.agentRun != nil || model.initialized { await model.stop() }",
     "if model.hasSession || model.agentRun != nil { await model.stop() }")
# iPad frames do not report portrait orientation; accept any orientation.
edit("Examples/CellUseDemo/ProbeModel.swift",
     "canArmControlDemo && latestFrame?.metadata.orientation == .portrait && latestFrame != nil",
     "canArmControlDemo && latestFrame != nil")
edit("Examples/CellUseDemo/GlideReconnect.swift",
     "if hasSession, let frame = latestFrame, frame.metadata.orientation != .portrait {",
     "if false, hasSession, let frame = latestFrame, frame.metadata.orientation != .portrait {")
edit("Examples/CellUseDemo/GlideLive.swift",
     "else if let frame, frame.metadata.orientation != .portrait { reason = .orientation }",
     "else if false { reason = .orientation }")
edit("Examples/CellUseDemo/GlideLive.swift",
     "if !model.inputReady || (frame != nil && frame?.metadata.orientation != .portrait) {",
     "if !model.inputReady {")
edit("Examples/CellUseDemo/GlideLive.swift",
     "f.metadata.orientation == .portrait && f.image.width == Int(originalSize.width) &&",
     "f.image.width == Int(originalSize.width) &&")
print("patch complete")

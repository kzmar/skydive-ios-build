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
print("patch complete")

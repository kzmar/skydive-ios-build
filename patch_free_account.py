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
edit("Examples/CellUseDemo/GlideReconnect.swift",
     "let target = devices.first(where:{ $0.id == selected.id && $0.reachability == .reachable })",
     "let target = devices.first(where:{ $0.id == selected.id })")
edit("Examples/CellUseDemo/ProbeModel.swift",
     "devices.contains(where: { $0.id == device.id && $0.reachability == .reachable })",
     "devices.contains(where: { $0.id == device.id })")
print("patch complete")

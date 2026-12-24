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
print("patch complete")

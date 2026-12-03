"""CAN FD for QNX in QEMU: frames cross from the QNX guest to the Linux host while the driver is replaced."""
from __future__ import annotations

from canvas import WIDTH, Canvas, Theme, mix, n
from shapes import fill_in, pct, rich, rrect, window

HEIGHT = 552
LOOP = 14.0
STOP, START, BACK = 5.0, 6.6, 7.9  # the driver stops, the supervisor acts, the new driver runs
TRAVEL = 1.6
BUS_Y = 380
BUS_X0, BUS_X1 = 356, 728
FRAME_W = 30

CSS = (
    fill_in(
        """
.fly{opacity:0;animation:fly @L@s linear infinite}
@keyframes fly{0%{opacity:0;transform:translateX(0)}.8%{opacity:1}@T1@{opacity:1}@T2@,100%{opacity:0;transform:translateX(@D@px)}}
.hit{opacity:0;animation:hit @L@s linear infinite}
@keyframes hit{0%{opacity:0}.6%{opacity:1}4%,100%{opacity:0}}
.on{animation:on @L@s linear infinite}
@keyframes on{0%,@S0@{opacity:1}@S1@,@B0@{opacity:0}@B1@,100%{opacity:1}}
.off{opacity:0;animation:off @L@s linear infinite}
.sup{opacity:0;animation:sup @L@s linear infinite}
.ring{opacity:0;transform-box:fill-box;transform-origin:center;animation:ring @L@s ease-out infinite}
@keyframes ring{0%,@B0@{opacity:0;transform:scale(1)}@B1@{opacity:.9;transform:scale(1)}@B2@,100%{opacity:0;transform:scale(1.1,1.36)}}
.c1,.c2,.c3,.c4,.still{opacity:0}
.c1{animation:c1 @L@s linear infinite}.c2{animation:c2 @L@s linear infinite}
.c3{animation:c3 @L@s linear infinite}.c4{animation:c4 @L@s linear infinite}
@media (prefers-reduced-motion:reduce){.still{opacity:1}}
""",
        L=n(LOOP),
        D=BUS_X1 - BUS_X0 - FRAME_W,
        T1=pct(TRAVEL - 0.12, LOOP),
        T2=pct(TRAVEL, LOOP),
        S0=pct(STOP - 0.2, LOOP),
        S1=pct(STOP, LOOP),
        B0=pct(BACK, LOOP),
        B1=pct(BACK + 0.2, LOOP),
        B2=pct(BACK + 1.1, LOOP),
    )
    + window("off", STOP, BACK - 0.05, LOOP, fade=0.2)
    + window("sup", START, BACK + 0.6, LOOP)
    + window("c1", 0, STOP - 0.35, LOOP)
    + window("c2", STOP, START - 0.35, LOOP)
    + window("c3", START, BACK - 0.35, LOOP)
    + window("c4", BACK, LOOP - 0.8, LOOP)
)


def can_fd(theme: Theme) -> str:
    t = theme
    c = Canvas(
        t,
        HEIGHT,
        "On QNX OS 8.0 in QEMU, the program ecu-sim sends CAN FD frames through the driver dev-can-ctucanfd and "
        "the emulated controller ctucan_pci to vcan0 on the Linux host, where candump prints them. "
        "When the driver stops, ctucan-supervisor starts a new one and ecu-sim reopens its devices.",
    )
    c.style(CSS)

    def box(x: float, y: float, w: float, name: str, role: str, fill: str = t.bg, stroke: str = t.line, name_fill: str = t.ink, role_fill: str = t.mute, dash: str = "") -> str:
        extra = 'stroke-width="1.5"' + (f' stroke-dasharray="{dash}"' if dash else "")
        return (
            rrect(x, y, w, 72, 12, fill, stroke, extra)
            + c.text(x + 18, y + 31, name, font="monomed", size=19, fill=name_fill)
            + c.text(x + 18, y + 55, role, size=17, fill=role_fill)
        )

    c.add(rrect(64, 56, 584, 396, 16, t.panel, t.line), rrect(700, 56, 516, 396, 16, t.panel, t.line))
    c.add(c.text(92, 97, "QNX OS 8.0 in QEMU", font="medium", size=18, fill=t.mute))
    c.add(c.text(728, 97, "Linux host", font="medium", size=18, fill=t.mute))

    wires = f"M224 192V232M224 304V344M842 192V344M1080 192V344M{BUS_X0} {BUS_Y}H{BUS_X1}"
    arrow = "M392 268H359M367 261l-8 7 8 7"
    c.add(f'<path d="{wires}{arrow}" fill="none" stroke="{t.faint}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
    c.add(c.text(240, 218, "/dev/can1/tx1", font="mono", size=15.5, fill=t.mute))
    c.add(c.text(858, 274, "SocketCAN", size=17, fill=t.mute))
    c.add(c.text(378, 362, "CAN FD frames", size=17, fill=t.mute))

    c.add(box(92, 120, 264, "ecu-sim", "sends telemetry"))
    c.add(box(92, 344, 264, "ctucan_pci", "emulated CAN FD controller"))
    c.add(box(392, 232, 236, "ctucan-supervisor", "supervisor"))
    c.add(box(728, 120, 228, "candump", "prints each frame"))
    c.add(box(972, 120, 216, "cansend", "sends a frame"))
    c.add(box(728, 344, 460, "vcan0", "virtual CAN bus"))

    # The driver, running and stopped.
    tint = mix(t.bg, t.accent, 0.13)
    c.add(f'<g class="a off">{box(92, 232, 264, "dev-can-ctucanfd", "stopped", stroke=t.faint, name_fill=t.faint, role_fill=t.faint, dash="5 5")}</g>')
    c.add(f'<g class="a on">{box(92, 232, 264, "dev-can-ctucanfd", "driver", fill=tint, stroke=t.accent)}</g>')
    c.add(f'<rect class="a ring" x="92" y="232" width="264" height="72" rx="12" fill="none" stroke="{t.accent}" stroke-width="2"/>')
    c.add(
        f'<g class="a sup">{rrect(392, 232, 236, 72, 12, "none", t.accent, "stroke-width=\'1.7\'")}'
        f'<path d="{arrow}" fill="none" stroke="{t.accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>'
    )

    launches = [0.2 + 0.5 * k for k in range(7)] + [BACK + 0.5 + 0.5 * k for k in range(8)]
    for d in launches:
        c.add(f'<rect class="a fly" style="--d:{n(d)}s" x="{BUS_X0}" y="{BUS_Y - 7}" width="{FRAME_W}" height="14" rx="4" fill="{t.accent}"/>')
        c.add(f'<rect class="a hit" style="--d:{n(d + TRAVEL)}s" x="728" y="120" width="228" height="72" rx="12" fill="none" stroke="{t.accent}" stroke-width="1.8"/>')

    m, s = "monomed", "text"
    captions = [
        ("a c1", [("ecu-sim", m, t.ink), (" sends CAN FD frames. ", s, t.mute), ("candump", m, t.ink), (" prints them on the Linux host.", s, t.mute)]),
        ("a c2", [("The driver is stopped on purpose.", s, t.ink2)]),
        ("a c3", [("ctucan-supervisor", m, t.ink), (" starts a new driver.", s, t.mute)]),
        ("a c4", [("ecu-sim", m, t.ink), (" reopens its devices and carries on.", s, t.mute)]),
        ("still", [("If the driver stops, ", s, t.mute), ("ctucan-supervisor", m, t.ink), (" starts a new one and ", s, t.mute), ("ecu-sim", m, t.ink), (" reopens its devices.", s, t.mute)]),
    ]
    for cls, parts in captions:
        c.add(rich(c, WIDTH / 2, 508, parts, 21, anchor="middle", attrs=f'class="{cls}"'))
    return c.render()

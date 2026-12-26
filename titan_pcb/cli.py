"""CLI simples: python -m titan_pcb <comando> ..."""

from __future__ import annotations

import argparse
import json


def _print(obj: object) -> None:
    if isinstance(obj, dict):
        print(json.dumps(obj, indent=2, ensure_ascii=False))
    else:
        print(obj)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="titan-pcb", description="Calculadoras PCB open source")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("er-effective", help="Er Effective (Hammerstad-Jensen)")
    p.add_argument("--w", type=float, default=17.0, help="largura (mil)")
    p.add_argument("--h", type=float, default=10.0, help="altura (mil)")
    p.add_argument("--er", type=float, default=4.6)
    p.add_argument("--freq", type=float, default=500.0, help="frequência (MHz)")
    p.add_argument("--copper", type=float, default=2.1, help="cobre total (mil)")

    p = sub.add_parser("reactance", help="XC-XL-Reactance")
    p.add_argument("--freq", type=float, default=1.0)
    p.add_argument("--freq-unit", default="MHz", choices=["GHz", "MHz", "KHz", "Hz"])
    p.add_argument("--cap", type=float, default=1.0)
    p.add_argument("--cap-unit", default="uF", choices=["uF", "nF", "pF"])
    p.add_argument("--ind", type=float, default=1.0)
    p.add_argument("--ind-unit", default="mH", choices=["mH", "uH", "nH"])

    p = sub.add_parser("wavelength", help="Wavelength Calculator")
    p.add_argument("--value", type=float, default=10.0)
    p.add_argument("--method", default="Period", choices=["Period", "Frequency"])
    p.add_argument("--period-unit", default="ns", choices=["ns", "ps"])
    p.add_argument("--freq-unit", default="MHz", choices=["GHz", "MHz", "KHz", "Hz"])
    p.add_argument("--er", type=float, default=4.0)
    p.add_argument("--divide", type=float, default=1.0)

    p = sub.add_parser("fusing", help="Fusing Current")
    p.add_argument("--w", type=float, default=10.0, help="largura (mil)")
    p.add_argument("--time", type=float, default=1.0)
    p.add_argument("--copper", type=float, default=2.1)
    p.add_argument("--ambient", type=float, default=22.0)
    p.add_argument("--multiplier", type=float, default=1.0)
    p.add_argument("--etch", default="2:1", choices=["1:1", "2:1", "none"])

    p = sub.add_parser("embedded-resistor", help="Embedded Resistors")
    p.add_argument("--rq", type=float, default=25.0)
    p.add_argument("--length", type=float, default=100.0)
    p.add_argument("--width", type=float, default=50.0)

    p = sub.add_parser("ppm-xtal", help="PPM-XTAL Calculator")
    p.add_argument("--load", type=float, default=10.0)
    p.add_argument("--stray", type=float, default=3.0)
    p.add_argument("--c1", type=float, default=14.0)
    p.add_argument("--c2", type=float, default=14.0)

    p = sub.add_parser("thermal", help="Thermal Management")
    p.add_argument("--rth", type=float, default=3.0)
    p.add_argument("--power", type=float, default=5.0)
    p.add_argument("--ambient", type=float, default=22.0)

    p = sub.add_parser("planar-inductor", help="Planar Inductors")
    p.add_argument("--turns", type=int, default=5)
    p.add_argument("--width", type=float, default=10.0)
    p.add_argument("--spacing", type=float, default=10.0)
    p.add_argument("--outer", type=float, default=350.0)
    p.add_argument("--shape", default="square", choices=["square", "hexagonal", "octagonal", "circular"])

    p = sub.add_parser("pdn", help="PDN Calculator")
    p.add_argument("--rail", type=float, default=5.0)
    p.add_argument("--current", type=float, default=2.0)
    p.add_argument("--transient", type=float, default=50.0)
    p.add_argument("--ripple", type=float, default=5.0)
    p.add_argument("--area", type=float, default=5.0)
    p.add_argument("--distance", type=float, default=2.0)
    p.add_argument("--er", type=float, default=4.6)
    p.add_argument("--freq", type=float, default=1.0, help="MHz")

    p = sub.add_parser("conversion-dist", help="Conversão de distância")
    p.add_argument("value", type=float)
    p.add_argument("--unit", default="mils", choices=["mils", "mm", "in", "um"])

    p = sub.add_parser("bandwidth", help="Bandwidth & Max Conductor Length")
    p.add_argument("--tr", type=float, default=1.0, help="risetime (ns)")
    p.add_argument("--er", type=float, default=4.6)
    p.add_argument("--sr-factor", type=float, default=0.25)
    p.add_argument("--passive", default="microstrip", choices=["microstrip", "stripline"])
    p.add_argument("--lambda-factor", type=float, default=1.0 / 7.0)

    p = sub.add_parser("spacing", help="Minimum Conductor Spacing IPC-2221C")
    p.add_argument("--voltage", type=float, default=501.0, help="tensão (V)")
    p.add_argument("--device", default="B2", help="classe: B1 interna; B2 externa sem revestimento; B4 com máscara de solda...")

    sub.add_parser("gui", help="Abre a interface gráfica")

    p = sub.add_parser("impedance", help="Conductor Impedance (microstrip)")
    p.add_argument("--w", type=float, default=17.0, help="largura (mil)")
    p.add_argument("--h", type=float, default=10.0, help="altura (mil)")
    p.add_argument("--er", type=float, default=4.6)
    p.add_argument("--freq", type=float, default=500.0, help="frequência (MHz)")
    p.add_argument("--copper", type=float, default=2.1, help="cobre total (mil)")

    p = sub.add_parser("wire", help="Wire gauge (AWG)")
    p.add_argument("--awg", default="4/0")
    p.add_argument("--load", type=float, default=5.0)
    p.add_argument("--length", type=float, default=10.0)

    args = parser.parse_args(argv)

    if args.cmd == "er-effective":
        from .er_effective import calc_er_effective
        _print(calc_er_effective(args.w, args.h, args.er, args.freq, copper_mil=args.copper).__dict__)
    elif args.cmd == "reactance":
        from .reactance import calculate
        _print(calculate(args.freq, args.cap, args.ind, freq_unit=args.freq_unit, cap_unit=args.cap_unit, ind_unit=args.ind_unit))
    elif args.cmd == "wavelength":
        from .wavelength import calculate
        _print(calculate(args.value, input_method=args.method, period_unit=args.period_unit, freq_unit=args.freq_unit, er_eff=args.er, divide_factor=args.divide))
    elif args.cmd == "fusing":
        from .fusing import fusing_current
        _print(fusing_current(args.w, args.time, copper_thickness_mil=args.copper, ambient_c=args.ambient, multiplier=args.multiplier, etch_factor=args.etch))
    elif args.cmd == "embedded-resistor":
        from .embedded_resistor import embedded_resistor
        _print(embedded_resistor(args.rq, args.length, args.width))
    elif args.cmd == "ppm-xtal":
        from .ppm_xtal import xtal_capacitors
        _print(xtal_capacitors(args.load, args.stray, args.c1, args.c2))
    elif args.cmd == "thermal":
        from .thermal import junction_temperature
        _print({"junction_temp_c": junction_temperature(args.rth, args.power, args.ambient)})
    elif args.cmd == "planar-inductor":
        from .planar_inductor import planar_inductor
        _print(planar_inductor(args.turns, args.width, args.spacing, args.outer, shape=args.shape))
    elif args.cmd == "pdn":
        from .pdn import plane_capacitance_pf, plane_reactance_ohm, target_impedance
        cap = plane_capacitance_pf(args.area, args.distance, args.er)
        _print({
            "target_impedance_ohm": target_impedance(args.rail, args.current, args.transient, args.ripple),
            "plane_capacitance_pf": cap,
            "plane_xc_ohm": plane_reactance_ohm(cap, args.freq * 1e6),
        })
    elif args.cmd == "conversion-dist":
        from .conversion import distance_convert
        _print(distance_convert(args.value, args.unit))
    elif args.cmd == "bandwidth":
        from .bandwidth import bandwidth_hz, frequency_domain, ipc2251_max_length_m, propagation_speed
        tr = args.tr * 1e-9
        _print({
            "bandwidth_hz": bandwidth_hz(tr),
            "propagation_speed_m_s": propagation_speed(args.er),
            "ipc2251": ipc2251_max_length_m(tr, args.er, sr_factor=args.sr_factor, passive_circuit=args.passive),
            "frequency_domain": frequency_domain(tr, lambda_factor=args.lambda_factor),
        })
    elif args.cmd == "spacing":
        from .spacing import range_for_voltage, spacing_for_voltage
        _print({"range": range_for_voltage(args.voltage), "spacing_mil": spacing_for_voltage(args.voltage, args.device)})
    elif args.cmd == "gui":
        from .gui import main as gui_main
        return gui_main()
    elif args.cmd == "impedance":
        from .conductor_impedance import microstrip_impedance
        _print(microstrip_impedance(args.w, args.h, args.er, args.freq, args.copper))
    elif args.cmd == "wire":
        from .mechanical import wire_gauge
        _print(wire_gauge(args.awg, args.load, args.length))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

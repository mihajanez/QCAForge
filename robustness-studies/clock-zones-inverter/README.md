# Inverter with the clock-zone boundary after the branch entrances (QCASim 1.6.0)

`designs/inverter-rt3.qcd` is assignment 011222222: wire end in zone 0, branch entrances in zone 1, all later cells in
zone 2. `designs/inverter-rt4.qcd` delays the output by one more zone (011222223). The order of the digits is (-120, 0),
(-120, 60), (-120, -60), (-60, -60), (-60, 60), (0, -60), (0, 60), (60, 0), (120, 0).

`sweeps/` and `results/` hold ICHA sweeps of `inverter-rt3` (relative permittivity `e3`; 100 displaced layouts at sigma =
1, 2 and 3 nm: `mc1`, `mc2`, `mc3`) with the refined protocol of campaign 04 (20 samples x 8
sub-steps, hold-phase latching, four cell update orders):

    qca-sim robustness run designs/inverter-rt3.qcd sweeps/<sweep>_inverter-rt3.json -o results/<sweep>_inverter-rt3.json --no-variants

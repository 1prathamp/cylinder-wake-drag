# Drag of a cylinder from its wake

You can work out the drag of a cylinder without touching it, just from how much it slows down the air behind it. My team did that in a wind tunnel and got between 0.75 and 0.90, when the published value is about 1.2. I simulated the same wake in OpenFOAM, where the real drag is known, and used our method on it. It comes out too low there too, and closer to the truth further back, just like in the lab. The biggest thing it leaves out is the pressure.

![The drag our method finds, in the lab and in the simulation](images/methods.png)

## Question

In a fluid mechanics lab at Purdue, my team put a 0.75 inch cylinder in a wind tunnel and moved a Pitot tube through its wake at 8, 12 and 16 cylinder widths behind it. Air that has been slowed down has lost push, and that push went into the cylinder. Add up the lost push across the wake and you get the drag coefficient, CD.

Two things were odd:

1. **It depends on where you measure.** We got 0.75, 0.84 and 0.90. The cylinder's drag can't change with where I hold the probe.
2. **It depends on what you measure with.** In a second tunnel we used a hot film, a tiny heated sensor, at 16 widths. It gave 0.09, ten times less.

Is the method wrong, or our measurements?

## Setup

| Setting | Value | Why |
| --- | --- | --- |
| Cylinder and wind speed | Both 1 | Only the Reynolds number and the distance to the walls matter |
| Reynolds number | 24,761 | Same as our von Kármán tunnel run, 19.1 m/s |
| Walls | 9.33 cylinder widths from the middle | Our 14 inch tunnel |
| Turbulence model | k-omega SST with transition | The front of the cylinder should be laminar at this speed |
| Mesh | 2D, 16,378 cells | Checked against 31,216 cells |
| Time | 120 time units, averaged over the last 80 | The wake needs time to start swinging regularly |
| Measuring points | Every 0.1 inch from wall to wall, 10 times per time unit | The same spacing as our Pitot tube |
| Incoming turbulence | 1% | A guess. We did not measure it |

At each point I save the speed and the pressure. From those I work out what a Pitot tube and a hot film would have read, because neither one sees the plain average speed. Both also pick up the swirls.

## Results

### The method, tested where the answer is known

| Widths behind the cylinder | 8 | 12 | 16 |
| --- | --- | --- | --- |
| **Simulation:** real drag, from the force on the cylinder | 1.64 | 1.64 | 1.64 |
| Simulation: full momentum balance | 1.66 | 1.64 | 1.65 |
| Simulation: our lab's method, with the plain average speed | 0.56 | 0.75 | 0.97 |
| Simulation: our lab's method, with what a Pitot tube reads | 0.03 | 0.42 | 0.84 |
| **Our lab:** Pitot tube, our lab's method | 0.75 | 0.84 | 0.90 |
| Our lab: compared with the air beside the wake | 0.98 | 1.11 | 1.24 |

**The physics works.** If I include everything, the lost push matches the force on the cylinder within 1% at all three places.

**The short version of it doesn't.** Our lab's method keeps only the average speed, and ignores any air that is faster than the wind in front. On the same simulated wake it finds only 34% to 59% of the drag, and more the further back you go. That is the same pattern we measured. So the numbers going up from 0.75 to 0.90 is what this method does this close to a cylinder, not bad luck with the probe.

**What is missing is the pressure.** In the full balance, the drop in pressure along the tunnel is worth about 2.0 of drag coefficient at all three places. The change in average speed takes away 0.1 to 0.4, because the air beside the wake speeds up between the walls, and the swirls take away 0.04 to 0.27. Our report listed the pressure as one possible error. In the simulation it is the main one.

**A better way with the same data.** Our air beside the wake went about 3% to 4% faster than the wind in front. If I compare the wake with that air, our lab values become 0.98, 1.11 and 1.24. The last one is close to the published 1.2. It is not a full fix: in the simulation the same trick still finds only 64% of the drag at 16 widths, using the Pitot readings.

### The wake itself

![Air speed behind the cylinder](images/wake.png)

The simulated average speed follows our measurements well, and the lowest speed is within 0.03 of ours at 8 and 12 widths. At 16 widths the simulated wake is deeper, 0.66 against 0.76. Our wake is wider at all three.

The dashed line doesn't fit at 8 widths. There, the simulated swirls are so strong that a Pitot tube would hardly see a wake, and ours clearly did. So the real swirls are weaker than mine. That is what I would expect, because my simulation is 2D and a real wake breaks up sideways.

![Spinning air behind the cylinder](images/swirls.png)

### The hot film

The hot film gave 0.09 for a smooth cylinder and 0.08 for a rough one. Our report had several ideas for why, and I can test two of them:

- **It can't tell forward from sideways.** True, but at 16 widths that only changes the simulated result from 0.97 to 0.85. It doesn't explain a factor of ten.
- **Fast air was ignored.** This one matters. The air beside the wake read about 19.9 m/s and the wind in front was taken as 19.0, so only 13 of 139 points counted. Compared with the air beside the wake, the result goes up from 0.09 to 0.32.

That still leaves most of the gap. The hot film saw a much weaker wake than the Pitot tube at the same distance, so the likely problem is its calibration. The tunnel's pressure at the same fan setting was 242 Pa when we calibrated it and 222 Pa when we measured. I can't check that from here.

I left the rough cylinder out of the simulation, because we did not write down how rough it was.

### A mistake in our report

Our results table says 1.10 at 16 widths, but the text next to it says 0.90. I worked it out again from the measured points and got 0.90, so the table is wrong.

## Check

| | OpenFOAM | Published |
| --- | --- | --- |
| Drag coefficient | 1.64 | 1.13 to 1.20 |
| Strouhal number, how often the swirls come off | 0.237 | about 0.20 |

The published values are from Norberg (1987) at Re 8,000, a third of ours, and the drag is only the pressure part. My drag is about 40% too high. Again the swirls are too strong in 2D. That is why I only use the simulation to test the method, where I compare it with its own real drag, and not to say what the cylinder's drag is.

**The mesh.** Smaller cells change the real drag from 1.64 to 1.61, and the full balance still matches it within 0.2%. Our method then finds 32% to 58% of the drag, so the conclusion doesn't depend on the mesh.

All the numbers are in [results/](results).

## Runs that went wrong

1. **The picture that wouldn't load.** I saved the runs in a compact format my plot script can't read. Fix: convert the last save, and use the readable format from now on.
2. **The points from the legend.** I read our hot film data off the graph in our report with a small script. It mistook four dots of the legend for data. Fix: I used the rough cylinder's values for those four points, which are far outside the wake.

## What I learned

A method can be right and still give the wrong answer, if I use it where its shortcuts don't hold. Testing it on a case where I already know the answer told me more than measuring again would have.

Not tested: a rough cylinder, the real turbulence in the tunnel, and measuring further back, where the method should work better.

## Run it yourself

You need OpenFOAM 14, gmsh and Python with Matplotlib. The normal run took about 25 minutes on 2 processor cores.

```bash
. /opt/openfoam14/etc/bashrc
./run_all.sh              # or only the normal mesh: ./run.sh
python3 wake.py
python3 compare.py
python3 plot_methods.py
python3 plot_wake.py
python3 plot_swirls.py
```

The lab data in [reference/](reference) was read off the graphs and tables in our report, so each speed can be off by about 0.03 m/s.

## Credits

The lab measurements were made by our lab team: Benton Struchtemeyer, Ian Ristad, Shabkaad Ahmed, Karna Gajjar and me. The simulation and this comparison are my own follow-up. The lab report and manual are not included.

## References

- C. Norberg, *Effect of Reynolds number and a low-intensity freestream turbulence on the flow around a circular cylinder*, Chalmers University of Technology (1987).

## License

The code is under the [MIT License](LICENSE).

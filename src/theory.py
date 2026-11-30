# Tiny Brains theory explainer: basic electrical & electronics, IoT, and logical reasoning.
# Every topic has a detailed answer and a simpler fallback, served when the user says
# "explain simpler", "I don't understand", "not clear", and similar follow-ups.
import re
from typing import Optional

from src.reasoning import REASONING_TOPICS, THEORY_WHY

THEORY_TOPICS = {
    # ------------------------------------------------------------------
    # Basic Electrical & Electronics
    # ------------------------------------------------------------------
    "ohms_law": {
        "title": "Ohm's Law",
        "category": "Basic Electrical",
        "patterns": [r"\bohms?\s+law\b", r"\bv\s*=\s*i\s*r\b",
                     r"\brelation(?:ship)?\s+between\s+voltage\s+(?:and\s+)?current\b"],
        "detailed": """Ohm's law says that the current through a conductor is directly proportional to the voltage across it, as long as the temperature stays the same.

#### Formula
- **V = I x R**
- **V** is voltage in volts (V), the push that moves charge.
- **I** is current in amperes (A), how much charge flows each second.
- **R** is resistance in ohms, how strongly the material opposes the flow.
- Rearranged: **I = V / R** and **R = V / I**.

#### Worked Example
A 12 V battery is connected across a 4 ohm resistor. What current flows?
- I = V / R = 12 / 4 = **3 A**
- The resistor turns electrical energy into heat at P = V x I = 12 x 3 = **36 W**.

#### Key Points
- Double the voltage and the current doubles (if R is fixed).
- Double the resistance and the current halves (if V is fixed).
- It holds for metal wires and resistors ("ohmic" conductors), but not for diodes, transistors or bulbs whose filament heats up a lot.""",
        "simple": """Think of electricity like water in a pipe.

- **Voltage** is how hard the water is pushed (the pump pressure).
- **Current** is how much water flows.
- **Resistance** is how narrow the pipe is.

Push harder and more water flows. Make the pipe narrower and less flows. That is all Ohm's law says: **Voltage = Current x Resistance**.

Example: a 12 V battery and a 4 ohm resistor give 12 / 4 = **3 amps**.

**In one line:** more push means more flow, more blockage means less flow.""",
    },
    "kirchhoff_laws": {
        "title": "Kirchhoff's Laws (KCL and KVL)",
        "category": "Basic Electrical",
        "patterns": [r"\bkirc?h+off?s?\b", r"\bkcl\b", r"\bkvl\b"],
        "detailed": """Kirchhoff's two laws let you analyse any circuit, even when it is too complex for simple series and parallel rules.

#### 1. Kirchhoff's Current Law (KCL)
- The total current entering a junction (node) equals the total current leaving it.
- Reason: charge is conserved; it cannot pile up at a point.
- Example: 5 A flows into a junction and 2 A leaves through one branch, so the other branch carries 5 - 2 = **3 A**.

#### 2. Kirchhoff's Voltage Law (KVL)
- Around any closed loop, the sum of voltage rises equals the sum of voltage drops (the total is zero).
- Reason: energy is conserved; a charge that goes round the loop ends with the same energy it started with.

#### Worked Example (KVL)
A 12 V battery drives a 2 ohm and a 4 ohm resistor in series.
- Total resistance = 2 + 4 = 6 ohms, so I = 12 / 6 = **2 A**.
- Drop across 2 ohm = 2 x 2 = 4 V; drop across 4 ohm = 2 x 4 = 8 V.
- Check with KVL: 12 - 4 - 8 = **0**. The loop balances.

#### How to Use Them
- Mark a current direction in each branch (a wrong guess just gives a negative answer).
- Write KCL at the junctions and KVL for each independent loop.
- Solve the equations together.""",
        "simple": """**Current law (KCL):** whatever flows into a junction must flow out, like cars at a roundabout. 5 cars in and 2 leave by one road, so 3 leave by the other.

**Voltage law (KVL):** go around any loop and the "push" you gain from the battery is used up completely by the parts in the loop. A 12 V battery with parts using 4 V and 8 V: 4 + 8 = 12, nothing left over.

**In one line:** nothing is lost at a junction, and every loop spends exactly the voltage it is given.""",
    },
    "series_parallel_resistors": {
        "title": "Resistors in Series and Parallel",
        "category": "Basic Electrical",
        "patterns": [r"\bresist(?:ors?|ances?)\s+in\s+(?:series|parallel)\b",
                     r"\b(?:series|parallel)\s+(?:and\s+(?:series|parallel)\s+)?(?:resistors?|circuits?|combination|connections?)\b",
                     r"\bequivalent\s+resistance\b"],
        "detailed": """Resistors can be joined end to end (series) or side by side (parallel), and each arrangement has its own rule for the total (equivalent) resistance.

#### Series
- One path only; the **same current** flows through every resistor.
- **R_total = R1 + R2 + R3 + ...**
- The voltage is shared: each resistor drops V = I x R.
- If one part breaks, the whole circuit stops (old-style fairy lights).

#### Parallel
- Several paths; every resistor gets the **same voltage**.
- **1 / R_total = 1 / R1 + 1 / R2 + 1 / R3 + ...**
- The current splits; the smallest resistor takes the most current.
- The total is always **smaller than the smallest** resistor.
- Shortcut for two resistors: R_total = (R1 x R2) / (R1 + R2). Two equal resistors give half of one.
- House wiring is parallel, so each appliance gets full voltage and works on its own.

#### Worked Example
Resistors of 2, 3 and 6 ohms:
- Series: 2 + 3 + 6 = **11 ohms**
- Parallel: 1/2 + 1/3 + 1/6 = 3/6 + 2/6 + 1/6 = 1, so R_total = **1 ohm**""",
        "simple": """**Series** is one single road with several toll gates in a row. Every car passes every gate, so the delays **add up**: 2 + 3 + 6 = 11 ohms.

**Parallel** is several roads side by side. Opening more roads makes traffic flow **easier**, so the total gets smaller than any single road: 2, 3 and 6 ohms in parallel give just 1 ohm.

**In one line:** series adds resistance, parallel reduces it.""",
    },
    "ac_vs_dc": {
        "title": "AC vs DC (Alternating and Direct Current)",
        "category": "Basic Electrical",
        "patterns": [r"\bac\s+(?:vs|versus|and|or)\s+dc\b", r"\bdc\s+(?:vs|versus|and|or)\s+ac\b",
                     r"\balternating\s+current\b", r"\bdirect\s+current\b"],
        "detailed": """The difference is the direction of flow: direct current (DC) flows one way, alternating current (AC) keeps reversing.

#### Direct Current (DC)
- Flows in **one direction** at a steady value.
- Sources: batteries, solar cells, phone chargers' output, USB.
- Used by electronics: phones, laptops, microcontrollers, LEDs.

#### Alternating Current (AC)
- Reverses direction many times a second, following a sine wave.
- Frequency: **50 Hz** in India, Europe and most of Asia (230 V); **60 Hz** in the USA (120 V).
- Supplied by power stations and the wall socket.

#### Why the Grid Uses AC
- A transformer can step AC voltage **up or down** easily; it does not work on steady DC.
- Power is sent at very high voltage, so the current is low and the heat loss in the wires (I x I x R) is small.
- Near homes, transformers step it back down to a safe level.

#### Converting Between Them
- **Rectifier** (diodes): AC to DC, as in every phone charger.
- **Inverter**: DC to AC, as in solar systems and UPS units.""",
        "simple": """**DC** flows in one direction only, like water running steadily down a slide. Batteries give DC.

**AC** keeps switching direction back and forth, like a saw moving forward and backward, 50 times a second in India. Wall sockets give AC.

Power companies use AC because it is easy to change its voltage with a transformer, which makes sending power over long distances cheaper. Your phone charger turns the AC from the wall into the DC your phone needs.

**In one line:** DC goes one way, AC goes back and forth.""",
    },
    "electric_power_energy": {
        "title": "Electric Power and Energy (Watts and kWh)",
        "category": "Basic Electrical",
        "patterns": [r"\belectric(?:al)?\s+(?:power|energy)\b", r"\bpower\s+(?:and|vs|versus)\s+energy\b",
                     r"\bp\s*=\s*v\s*i\b", r"\bkwh\b", r"\bkilowatt\s*hours?\b", r"\belectricity\s+bill\b",
                     r"\bunits?\s+of\s+electricity\b"],
        "detailed": """Power is how fast electrical energy is used; energy is the total used over a period of time.

#### Power
- **P = V x I** (watts = volts x amps)
- Using Ohm's law it can also be written **P = I x I x R** or **P = V x V / R**.
- Example: a device on 230 V drawing 2 A uses 230 x 2 = **460 W**.

#### Energy
- **Energy = Power x Time**
- Electricity boards bill in **kilowatt-hours (kWh)**, also called "units". 1 kWh = 1000 W used for 1 hour.

#### Worked Example: Electricity Bill
A 1000 W heater runs 2 hours a day for 30 days.
- Energy = 1000 W x 2 h x 30 = 60,000 Wh = **60 kWh (60 units)**
- At a price of 8 per unit, the cost is 60 x 8 = **480**.

#### Quick Comparisons
- A 60 W bulb for 5 hours: 60 x 5 = 300 Wh = 0.3 kWh.
- A 10 W LED gives similar light for one sixth of the energy, which is why LEDs cut bills.""",
        "simple": """**Power** (watts) is how fast something eats electricity, like the speed a tap runs. **Energy** (kWh, or "units") is the total eaten, like the water collected in a bucket.

To get energy, multiply power by time. A 1000 W heater running 2 hours a day for 30 days uses 1 kW x 2 x 30 = **60 units**. At 8 per unit, that costs 480.

**In one line:** watts say how fast, units say how much in total.""",
    },
    "capacitor": {
        "title": "Capacitors",
        "category": "Basic Electronics",
        "patterns": [r"\bcapacitors?\b", r"\bcapacitance\b"],
        "detailed": """A capacitor stores electrical energy in an electric field between two metal plates separated by an insulator (the dielectric).

#### How It Works
- Connect a voltage: one plate collects positive charge, the other negative.
- Charge stored: **Q = C x V** (coulombs = farads x volts).
- Energy stored: **E = 1/2 x C x V x V** (joules).
- Unit: the farad (F). Real parts are usually microfarads (uF) or picofarads (pF).

#### Charging Time
- With a resistor in series, the time constant is **tau = R x C** (seconds).
- After 1 tau it is about 63% charged; after 5 tau it is practically full (over 99%).

#### Behaviour
- **Blocks steady DC** once charged, but **passes AC** (it keeps charging and discharging).
- Resists sudden changes in voltage, so it smooths ripples.

#### Worked Example
A 100 uF capacitor is charged to 12 V through a 10 kilo-ohm resistor.
- Q = 0.0001 x 12 = **0.0012 C**
- E = 0.5 x 0.0001 x 12 x 12 = **0.0072 J**
- tau = 10,000 x 0.0001 = **1 second**, so it is nearly full after about 5 seconds.

#### Uses
- Smoothing the output of power supplies, timing circuits, filters, camera flashes, and blocking DC between amplifier stages.""",
        "simple": """A capacitor is like a tiny, very fast rechargeable tank for electricity. It fills up with charge when voltage is applied and can release it quickly.

- It fills fast and empties fast, unlike a battery, which stores much more but slowly.
- Once full, steady DC cannot pass through it, but changing signals (AC) can.
- In chargers it acts like a shock absorber, smoothing bumpy voltage into a steady one.

**In one line:** a capacitor is a small, quick storage tank for charge.""",
    },
    "transformer": {
        "title": "Transformers (Electrical)",
        "category": "Basic Electrical",
        "patterns": [r"\b(?:electrical|step\s*up|step\s*down|power|distribution)\s+transformers?\b",
                     r"\btransformers?\s+(?:turns|windings?|ratio|emf|working\s+principle|losses|core|in\s+electrical)\b",
                     r"\bturns\s+ratio\b"],
        "detailed": """A transformer changes an AC voltage to a higher or lower value using two coils wound on a shared iron core.

#### Working Principle (Mutual Induction)
- AC in the **primary** coil creates a changing magnetic field in the core.
- That changing field induces a voltage in the **secondary** coil.
- It needs a *changing* field, so a transformer does **not** work on steady DC.

#### Turns Ratio Formula (ideal transformer)
- **Vs / Vp = Ns / Np**
- Power in equals power out, so current changes the opposite way: **Is / Ip = Np / Ns**.
- Step-up: more secondary turns, higher voltage, lower current.
- Step-down: fewer secondary turns, lower voltage, higher current.

#### Worked Example
Primary: 230 V with 1000 turns. Secondary: 50 turns.
- Vs = 230 x 50 / 1000 = **11.5 V** (step-down)
- The secondary current is 1000 / 50 = 20 times the primary current.

#### Losses and Efficiency
- Copper loss (heat in the windings), iron loss (hysteresis and eddy currents in the core).
- A laminated core (thin insulated sheets) cuts eddy currents.
- Large transformers reach about 95 to 99% efficiency.""",
        "simple": """A transformer is a voltage changer for AC, like a gearbox for electricity.

Two coils of wire share an iron core. The coil with more turns has the higher voltage. If the input coil has 1000 turns and the output coil has 50, the voltage drops 20 times: 230 V becomes 11.5 V.

It only works with AC, because it needs the magnetism to keep changing.

**In one line:** more turns means more volts, fewer turns means fewer volts.""",
    },
    "diode": {
        "title": "Diodes and the PN Junction",
        "category": "Basic Electronics",
        "patterns": [r"\bdiodes?\b", r"\bp\s?n\s+junction\b", r"\brectifiers?\b",
                     r"\bforward\s+(?:and\s+reverse\s+)?bias(?:ed|ing)?\b", r"\breverse\s+bias(?:ed|ing)?\b"],
        "detailed": """A diode is a one-way valve for current, made by joining P-type and N-type semiconductor (a PN junction).

#### The PN Junction
- P side has extra "holes" (positive carriers); N side has extra electrons.
- Where they meet, carriers cancel out and leave a thin **depletion region** that acts as a barrier.

#### Forward Bias (diode ON)
- Positive terminal to P (anode), negative to N (cathode).
- The barrier shrinks; current flows once the voltage passes about **0.7 V for silicon** (0.3 V for germanium).

#### Reverse Bias (diode OFF)
- Polarity reversed; the barrier widens and only a tiny leakage current flows.
- Too much reverse voltage causes breakdown. **Zener diodes** are built to use this safely for voltage regulation.

#### Common Types and Uses
- **Rectifier**: converts AC to DC (half-wave, full-wave, bridge rectifier of 4 diodes).
- **LED**: emits light when forward biased.
- **Zener**: holds a fixed voltage.
- Protection: blocks reverse battery connection.

#### Worked Example: LED Resistor
A red LED (2 V drop, 15 mA) on a 5 V supply needs a series resistor:
- R = (5 - 2) / 0.015 = **200 ohms**""",
        "simple": """A diode is a one-way door for electricity. Current can go through in one direction, and the door stays shut in the other.

- Connected the right way round (forward), it lets current through after a small "toll" of about 0.7 V.
- Connected backwards (reverse), it blocks the current.

That is how chargers turn AC (back and forth) into DC (one way): the diodes only let the current pass in one direction. An LED is a special diode that also glows.

**In one line:** a diode lets current flow one way only.""",
    },
    "transistor": {
        "title": "Transistors (BJT and MOSFET)",
        "category": "Basic Electronics",
        "patterns": [r"\btransistors?\b", r"\bbjt\b", r"\bmosfets?\b", r"\bnpn\b", r"\bpnp\b"],
        "detailed": """A transistor is a semiconductor device where a small signal controls a much larger current, so it works as an **amplifier** or an electronic **switch**.

#### BJT (Bipolar Junction Transistor)
- Three terminals: **Emitter, Base, Collector**. Two types: **NPN** and **PNP**.
- A small base current controls a large collector current: **Ic = beta x Ib**, where beta (current gain) is often 100 to 300.

#### Operating Regions
- **Cut-off**: no base current, transistor OFF (switch open).
- **Saturation**: enough base current, fully ON (switch closed).
- **Active**: in between; output follows input, used for amplification.

#### MOSFET
- Terminals: **Gate, Drain, Source**. The **gate voltage** (not current) controls the flow.
- Almost no gate current, so it wastes very little power. Modern chips use billions of tiny MOSFETs.

#### Worked Example
An NPN transistor with beta = 100 gets a base current of 0.1 mA.
- Ic = 100 x 0.1 mA = **10 mA**
- A microcontroller pin that can only supply a few mA can therefore switch a relay or motor through a transistor.

#### Uses
- Switching motors, relays and LEDs; audio amplifiers; logic gates and every processor and memory chip.""",
        "simple": """A transistor is an electronic tap. A small turn of the handle (a tiny current or voltage at the control pin) controls a big flow of water (a large current).

- Turn it fully on or fully off and it is a **switch**. Computers use billions of these switches to work with 1s and 0s.
- Turn it part way and the big flow copies the small signal, only stronger. That is an **amplifier**, as in a speaker system.

Example: with a gain of 100, a tiny 0.1 mA control current lets 10 mA flow.

**In one line:** a small signal controls a big current.""",
    },
    "logic_gates": {
        "title": "Logic Gates and Truth Tables",
        "category": "Digital Electronics",
        "patterns": [r"\blogic\s+gates?\b", r"\b(?:and|or|not|nand|nor|xor|xnor|ex\s?or)\s+gates?\b",
                     r"\buniversal\s+gates?\b", r"\btruth\s+tables?\b"],
        "detailed": """Logic gates are the basic building blocks of digital circuits. Each takes one or more binary inputs (0 or 1) and gives one output by a fixed rule.

#### The Basic Gates
- **AND** (A.B): output 1 only if **all** inputs are 1.
- **OR** (A + B): output 1 if **at least one** input is 1.
- **NOT** (A'): flips the input; 1 becomes 0 and 0 becomes 1.
- **NAND**: AND followed by NOT; output 0 only when all inputs are 1.
- **NOR**: OR followed by NOT; output 1 only when all inputs are 0.
- **XOR**: output 1 when the inputs are **different**.
- **XNOR**: output 1 when the inputs are **the same**.

#### Truth Table (two inputs A and B)
- A=0, B=0: AND 0, OR 0, NAND 1, NOR 1, XOR 0, XNOR 1
- A=0, B=1: AND 0, OR 1, NAND 1, NOR 0, XOR 1, XNOR 0
- A=1, B=0: AND 0, OR 1, NAND 1, NOR 0, XOR 1, XNOR 0
- A=1, B=1: AND 1, OR 1, NAND 0, NOR 0, XOR 0, XNOR 1

#### Universal Gates
- **NAND** and **NOR** are universal: any other gate can be built using only one of them.
- Example: NOT from NAND = connect both inputs together.

#### Real Uses
- A half adder adds two bits using one XOR (sum) and one AND (carry). Processors are built from millions of such gates.""",
        "simple": """Logic gates are tiny decision makers that only understand yes (1) and no (0).

- **AND**: "I go out only if it is sunny AND I am free." Both must be yes.
- **OR**: "I am happy if I get tea OR coffee." Either one is enough.
- **NOT**: says the opposite. Yes becomes no.
- **XOR**: yes only when the two answers are different, like a staircase light controlled by two switches.
- **NAND / NOR**: the opposite answers of AND / OR.

Computers combine millions of these simple yes/no decisions to do everything they do.

**In one line:** gates turn yes/no inputs into a yes/no answer by a fixed rule.""",
    },

    # ------------------------------------------------------------------
    # Internet of Things (IoT)
    # ------------------------------------------------------------------
    "iot_security": {
        "title": "IoT Security: Threats and Best Practices",
        "category": "Internet of Things",
        "patterns": [r"\biot\s+(?:security|attacks?|threats?|vulnerabilit\w+|risks?|privacy)\b",
                     r"\bsecurity\s+(?:in|of|for)\s+iot\b", r"\bsecur\w*\s+iot\s+devices?\b", r"\bmirai\b"],
        "detailed": """IoT devices are often cheap, always online and rarely updated, which makes them easy targets.

#### Common Threats
- **Default or weak passwords** (admin/admin). The 2016 **Mirai** botnet took over hundreds of thousands of cameras and routers this way and used them for huge DDoS attacks.
- **Unpatched firmware** with known bugs.
- **Unencrypted traffic**, so data and commands can be read or changed.
- **Insecure cloud APIs and mobile apps** that control the devices.
- **Physical access**: open debug ports (UART, JTAG) let attackers dump the firmware.
- Small devices have little memory or CPU, so strong security is harder to fit.

#### Best Practices
- A **unique password or certificate** per device; force a change on first setup.
- **Encrypt** traffic with TLS (MQTT over port 8883, HTTPS) or DTLS for UDP.
- **Signed over-the-air (OTA) updates** and **secure boot**, so only trusted firmware runs.
- **Network segmentation**: put IoT devices on a separate network or VLAN.
- Disable unused ports and services; give each device least privilege.
- Monitor for unusual traffic and plan for end-of-life devices.
- Reference: the OWASP IoT Top 10 lists the most common weaknesses.""",
        "simple": """Smart devices are like extra doors into your home network. If one door has a weak lock, a thief can get in.

The biggest problems are simple ones: devices left with the factory password, never updated, and sending data without encryption. In 2016 the Mirai attack took over hundreds of thousands of cameras just by trying default passwords.

To stay safe: change default passwords, keep firmware updated, use encrypted connections, and keep smart devices on a separate Wi-Fi network.

**In one line:** strong unique passwords, updates and encryption close most IoT doors.""",
    },
    "iot_architecture": {
        "title": "IoT Architecture (Layers)",
        "category": "Internet of Things",
        "patterns": [r"\biot\s+architecture\b", r"\barchitecture\s+of\s+(?:an?\s+)?(?:iot|internet\s+of\s+things)\b",
                     r"\blayers?\s+(?:of|in)\s+iot\b", r"\biot\s+layers?\b", r"\b(?:3|4|5|three|four|five)\s+layer\s+iot\b"],
        "detailed": """IoT systems are usually described in layers, each with one job, from sensing the world to showing results to people.

#### The 3-Layer Model
- **Perception (sensing) layer**: sensors and actuators that measure the world and act on it.
- **Network layer**: carries the data (Wi-Fi, Bluetooth, Zigbee, LoRaWAN, cellular, gateways).
- **Application layer**: the service the user sees, such as a smart home app or a dashboard.

#### The 5-Layer Model (more detailed)
- **Perception layer**: sensors and actuators.
- **Transport layer**: moves data from devices to the processing system.
- **Processing (middleware) layer**: stores, filters and analyses data (cloud, databases, edge servers).
- **Application layer**: delivers the service to users.
- **Business layer**: manages the whole system, business models and privacy.

#### Example: Smart Irrigation
- A soil moisture sensor reads 18% (perception).
- The reading travels over LoRaWAN to a gateway and the internet (network / transport).
- The cloud compares it with a 25% threshold (processing).
- The farmer's app shows "Field dry, pump ON", and the pump starts (application).""",
        "simple": """Think of IoT like a human body.

- **Senses** (perception layer): sensors are the eyes and skin that notice things like temperature.
- **Nerves** (network layer): Wi-Fi or other links carry the message.
- **Brain** (processing layer): the cloud or a computer decides what the data means.
- **Hands and voice** (application layer): the app shows you the result or switches something on.

Example: a soil sensor feels dry soil, sends it over the network, the cloud decides "water needed", and the app turns on the pump.

**In one line:** sense, send, think, act.""",
    },
    "iot_protocols_connectivity": {
        "title": "IoT Connectivity and Protocols (Wi-Fi, BLE, Zigbee, LoRaWAN, CoAP)",
        "category": "Internet of Things",
        # Bare "lora" is not matched: "LoRA" is also the AI fine-tuning method.
        "patterns": [r"\b(?:zigbee|lorawan|nb\s?iot|lte\s?m|bluetooth\s+low\s+energy|ble|coap|z\s?wave)\b",
                     r"\blora\s+(?:radio|network|networks|module|gateway|modulation|iot|range)\b",
                     r"\biot\s+(?:communication|connectivity|protocols?|networks?|networking|wireless)\b",
                     r"\b(?:protocols?|wireless\s+technolog(?:y|ies))\s+(?:for|in|used\s+in)\s+iot\b"],
        "detailed": """IoT devices pick a connection based on three trade-offs: range, data rate and battery life. You rarely get all three.

#### Wireless Technologies
- **Wi-Fi**: high data rate, about 50 m indoors, high power. Good for cameras and mains-powered devices.
- **Bluetooth Low Energy (BLE)**: short range (about 10 to 100 m), very low power. Wearables, fitness bands, beacons.
- **Zigbee / Z-Wave**: low power **mesh** networks where devices relay for each other. Smart bulbs, locks, sensors.
- **LoRaWAN**: long range (about 2 to 15 km), tiny data rate, batteries can last years. Farms, meters, city sensors.
- **NB-IoT / LTE-M**: cellular IoT using the mobile network; wide coverage with a SIM.

#### Application Protocols (how messages are formatted)
- **MQTT**: lightweight publish/subscribe over TCP through a broker; the most common IoT protocol.
- **CoAP**: REST-like (GET, POST) but over UDP; built for very constrained devices.
- **HTTP/HTTPS**: universal and simple, but heavier for small battery devices.

#### How to Choose
- Camera at home: Wi-Fi. Fitness band: BLE. Smart bulbs: Zigbee. Soil sensor 5 km away: LoRaWAN. Delivery truck: cellular.""",
        "simple": """IoT devices talk using different "languages of distance".

- **Wi-Fi**: fast talking across a house, but tiring (uses lots of battery).
- **Bluetooth (BLE)**: whispering to someone nearby, uses very little battery. Smartwatches use it.
- **Zigbee**: neighbours passing a message along a chain. Smart bulbs use it.
- **LoRaWAN**: shouting a short message across many kilometres. Farm sensors use it.
- **MQTT / CoAP**: the "grammar" the message is written in, kept short so small devices can handle it.

**In one line:** pick the link by how far, how much data and how long the battery must last.""",
    },
    "mqtt": {
        "title": "MQTT Protocol",
        "category": "Internet of Things",
        "patterns": [r"\bmqtt\b"],
        "detailed": """MQTT (Message Queuing Telemetry Transport) is a lightweight **publish/subscribe** messaging protocol that runs over TCP and is the most popular protocol in IoT.

#### Main Parts
- **Broker**: the central server that receives every message and forwards it (for example Mosquitto or EMQX).
- **Publisher**: a client that sends data to a **topic**, such as `home/livingroom/temperature`.
- **Subscriber**: a client that asks the broker for every message on a topic.
- Publishers and subscribers never talk directly, so each side can be added or removed freely.

#### Topics and Wildcards
- `+` matches one level: `home/+/temperature` gets every room's temperature.
- `#` matches all remaining levels: `home/#` gets everything in the home.

#### Quality of Service (QoS)
- **QoS 0**: at most once (fire and forget).
- **QoS 1**: at least once (may arrive twice).
- **QoS 2**: exactly once (slowest, safest).

#### Useful Features
- **Retained message**: the broker keeps the last value so new subscribers get it immediately.
- **Last Will and Testament**: the broker announces when a device disconnects unexpectedly.
- Ports: **1883** (plain) and **8883** (TLS encrypted).

#### Why IoT Uses It
- A header as small as 2 bytes, low bandwidth, and it copes well with unreliable networks.

#### Example Flow
- A sensor publishes `24.5` to `home/livingroom/temperature`; a phone app and a fan controller subscribed to that topic both receive it within milliseconds.""",
        "simple": """MQTT works like a group chat with a post office in the middle.

- Devices **publish** (post) messages to a named topic, like "home/temperature".
- Anyone who **subscribed** to that topic gets the message.
- The **broker** is the post office that delivers everything, so devices never need to know about each other.

A temperature sensor posts "24.5", and your phone app and the fan both receive it instantly. It is popular because the messages are tiny and work even on weak networks.

**In one line:** devices post to topics, a broker delivers to whoever subscribed.""",
    },
    "microcontroller_boards": {
        "title": "Microcontroller vs Microprocessor (Arduino, ESP32, Raspberry Pi)",
        "category": "Internet of Things",
        "patterns": [r"\barduino\b", r"\braspberry\s+pi\b", r"\besp\s?32\b", r"\besp\s?8266\b", r"\bmicrocontrollers?\b",
                     r"\bmicroprocessor\s+(?:vs|and|versus)\s+microcontroller\b"],
        "detailed": """A microcontroller is a small computer on one chip that runs a single program; a microprocessor is the CPU of a full computer that needs separate memory and usually runs an operating system.

#### Microcontroller (MCU)
- CPU, RAM, flash memory and input/output pins on **one chip**.
- No operating system; starts instantly and runs one program in a loop.
- Very low power and precise timing (real-time control).
- **Arduino Uno**: ATmega328P at 16 MHz, 32 KB flash, 2 KB RAM, 14 digital pins and 6 analog inputs.
- **ESP32**: up to 240 MHz dual core with built-in **Wi-Fi and Bluetooth**, a favourite for IoT.

#### Microprocessor-Based Board
- **Raspberry Pi**: an ARM processor with 1 GB or more of RAM, runs **Linux**, has HDMI, USB, camera support and networking.
- Can run Python, databases, web servers and even simple AI models.
- Uses more power, takes time to boot, and has no built-in analog input (needs an external ADC).

#### When to Use Which
- Read a sensor and switch a relay on batteries: **Arduino or ESP32**.
- Send sensor data over Wi-Fi cheaply: **ESP32**.
- Run a camera with image processing, a local dashboard or a gateway: **Raspberry Pi**.
- Many projects combine them: ESP32 sensor nodes reporting to a Raspberry Pi gateway.""",
        "simple": """An **Arduino** (microcontroller) is like a dedicated kitchen timer: it does one job, starts instantly and runs on a tiny battery for a long time.

A **Raspberry Pi** (microprocessor board) is like a small laptop: it runs Linux, can do many jobs at once, connect a screen and run programs, but uses more power and takes time to start.

An **ESP32** is a microcontroller with Wi-Fi and Bluetooth built in, which makes it a favourite for IoT gadgets.

**In one line:** Arduino and ESP32 for simple control, Raspberry Pi when you need a real computer.""",
    },
    "sensors_actuators": {
        "title": "Sensors and Actuators",
        "category": "Internet of Things",
        "patterns": [r"\bsensors?\s+(?:and|vs|versus)\s+actuators?\b", r"\bactuators?\b", r"\bwhat\s+is\s+an?\s+sensor\b",
                     r"\btypes\s+of\s+sensors?\b", r"\biot\s+sensors?\b", r"\bsensors?\s+(?:used\s+)?in\s+iot\b",
                     r"\bhow\s+(?:does|do)\s+(?:an?\s+)?sensors?\s+work\b"],
        "detailed": """Sensors and actuators are how an IoT system touches the physical world: sensors are the inputs, actuators are the outputs.

#### Sensor (input)
- Converts a physical quantity (heat, light, motion, distance) into an electrical signal.
- **Analog sensors** give a varying voltage (read with an ADC); **digital sensors** send on/off or data packets.
- Common examples:
  - **DHT11 / DHT22**: temperature and humidity
  - **LDR**: light level
  - **PIR**: human motion
  - **HC-SR04**: ultrasonic distance
  - **MQ-2**: smoke and gas
  - **Soil moisture sensor**, **accelerometer** (MPU6050)

#### Actuator (output)
- Converts an electrical signal into physical action.
- Examples: DC motor, **servo motor** (precise angle), stepper motor, **relay** (switches mains loads), solenoid valve, buzzer, LED.

#### Example: Automatic Street Light
- An LDR senses darkness (sensor).
- The microcontroller reads the value and decides it is night.
- It energises a relay, which switches on the lamp (actuator).

#### Key Point
- Microcontroller pins give only a few milliamps, so motors and lamps are driven through a transistor, motor driver or relay.""",
        "simple": """A **sensor** is the device's sense organ: it notices something and reports it, like your skin feeling heat. A temperature sensor tells the system "it is 30 degrees".

An **actuator** is the device's muscle: it does something physical, like a motor that opens a window or a relay that switches on a light.

Example: a light sensor notices it is dark, and the system tells a relay (actuator) to switch on the street light.

**In one line:** sensors feel, actuators act.""",
    },
    "edge_fog_cloud": {
        "title": "Edge, Fog and Cloud Computing in IoT",
        "category": "Internet of Things",
        "patterns": [r"\bedge\s+computing\b", r"\bfog\s+computing\b", r"\bedge\s+(?:vs|and|versus)\s+(?:fog|cloud)\b",
                     r"\bfog\s+(?:vs|and|versus)\s+cloud\b"],
        "detailed": """Edge, fog and cloud describe **where** IoT data is processed: on the device, near it, or in a distant data centre.

#### Cloud Computing
- Data is sent to large remote data centres.
- Huge storage and computing power; good for long-term analytics and training models.
- Downsides: delay (latency), needs internet, and bandwidth costs for large data such as video.

#### Edge Computing
- Processing happens **on or right next to the device** (the sensor, camera or a local gateway).
- Very low latency, works offline, sends less data, and keeps private data local.
- Limited power and storage.

#### Fog Computing
- A middle layer between edge and cloud: local servers or gateways that serve many devices in an area, such as a factory floor.

#### Example: Factory Safety Camera
- **Edge**: the camera detects a person entering a danger zone and stops the machine in milliseconds.
- **Fog**: a factory server combines all cameras and machines for the shift report.
- **Cloud**: months of data are analysed to predict machine failures.

#### Rule of Thumb
- Needs an instant reaction: edge. Needs a big picture or heavy computing: cloud.""",
        "simple": """Imagine a hand touching a hot stove.

- **Edge**: your reflex pulls the hand away instantly, without waiting for the brain. A device that decides on the spot is edge computing.
- **Fog**: a local helper nearby, like a manager in the same building who looks after several workers.
- **Cloud**: the head office far away. It is smart and has lots of resources, but messages take longer to get there.

Use the edge when the reaction must be instant, and the cloud for heavy, long-term thinking.

**In one line:** edge is near and fast, cloud is far and powerful.""",
    },
    "iot_applications": {
        "title": "Applications of IoT",
        "category": "Internet of Things",
        "patterns": [r"\biot\s+(?:applications?|use\s+cases?|examples?|projects?)\b",
                     r"\b(?:applications?|uses?|examples?)\s+of\s+(?:iot|internet\s+of\s+things)\b",
                     r"\bsmart\s+(?:home|homes|city|cities|agriculture|farming)\b", r"\biiot\b", r"\bindustrial\s+iot\b"],
        "detailed": """IoT is used wherever measuring something automatically and acting on it saves time, money or lives.

#### Smart Home
- Smart lights, plugs, thermostats, door locks and cameras controlled by phone or voice.
- Example: the thermostat learns your schedule and cools the room before you arrive.

#### Healthcare
- Wearables track heart rate, oxygen level and sleep.
- Remote patient monitoring alerts a doctor when readings go out of range.

#### Agriculture
- Soil moisture sensors switch irrigation on only when needed, saving water.
- Weather stations and livestock trackers.

#### Industrial IoT (IIoT)
- **Predictive maintenance**: vibration and temperature sensors on motors spot failure early, before the line stops.
- Tracking machine efficiency in real time.

#### Smart Cities
- Smart parking shows free spaces, street lights dim when roads are empty, bins report when full, traffic signals adapt to traffic.

#### Logistics and Energy
- GPS trackers on trucks and cold-chain temperature loggers for medicines.
- Smart electricity meters send readings automatically.""",
        "simple": """IoT means everyday things that can sense, connect to the internet and act by themselves. Some examples:

- **Home**: lights you switch off from your phone, a door camera that alerts you.
- **Health**: a smartwatch that tells your doctor if your heart rate is unusual.
- **Farms**: sensors that water the crops only when the soil is dry.
- **Factories**: machines that warn they are about to break before they do.
- **Cities**: parking apps that show free spots, street lights that dim when nobody is around.

**In one line:** IoT lets ordinary things measure, report and react on their own.""",
    },
    "adc_pwm": {
        "title": "Analog vs Digital Signals, ADC and PWM",
        "category": "Internet of Things",
        "patterns": [r"\banalog\s+(?:vs|and|versus)\s+digital\b", r"\bdigital\s+(?:vs|and|versus)\s+analog\b",
                     r"\badc\b", r"\banalog\s+to\s+digital\b", r"\bpwm\b", r"\bpulse\s+width\s+modulation\b",
                     r"\bduty\s+cycle\b"],
        "detailed": """Microcontrollers are digital, but the real world is analog. An ADC brings analog values in, and PWM fakes analog values going out.

#### Analog vs Digital
- **Analog**: any value in a range (0 V, 1.37 V, 2.5 V ...), like a temperature that changes smoothly.
- **Digital**: only two levels, 0 (LOW) and 1 (HIGH).

#### ADC (Analog-to-Digital Converter)
- Turns a voltage into a number. An n-bit ADC has 2^n steps.
- **Arduino Uno**: 10-bit, readings 0 to 1023 for 0 to 5 V, each step about 4.9 mV.
  - Voltage = reading x 5 / 1023. A reading of 512 is about **2.5 V**.
- **ESP32**: 12-bit, readings 0 to 4095.

#### PWM (Pulse Width Modulation)
- The pin switches fully ON and OFF very quickly; the **duty cycle** is the percentage of time it is ON.
- Average voltage = duty cycle x supply voltage. 25% duty on 5 V gives about **1.25 V** on average.
- Arduino `analogWrite(pin, value)` takes 0 to 255: 0 is 0%, 127 is about 50%, 255 is 100%.

#### Uses
- ADC: reading potentiometers, LDRs, analog temperature and gas sensors.
- PWM: dimming LEDs, controlling DC motor speed, positioning servo motors.""",
        "simple": """**Analog** is like a dimmer knob: any level in between. **Digital** is like a light switch: only ON or OFF.

- An **ADC** is a translator that measures an analog voltage and turns it into a number the chip understands. On an Arduino, 0 V reads as 0 and 5 V reads as 1023.
- **PWM** goes the other way: the chip flicks a pin ON and OFF so fast that the LED or motor only "feels" the average. ON a quarter of the time feels like a quarter of the power.

**In one line:** ADC reads the in-between world, PWM imitates it by fast switching.""",
    },
    "what_is_iot": {
        "title": "What is IoT (Internet of Things)?",
        "category": "Internet of Things",
        "patterns": [r"\binternet\s+of\s+things\b", r"\bwhat\s+(?:is|are)\s+(?:an?\s+|the\s+)?iot\b",
                     r"\b(?:explain|define|definition\s+of|introduction\s+to|basics\s+of|meaning\s+of)\s+iot\b",
                     r"\biot\s+(?:basics|definition|meaning|introduction|devices?)\b", r"\bhow\s+does\s+iot\s+work\b", r"^iot$"],
        "detailed": """The Internet of Things (IoT) is a network of physical objects fitted with sensors, software and connectivity so they can collect data, share it over the internet and act on it, often without a person involved.

#### Four Building Blocks
- **Devices and sensors**: measure the world (temperature, motion, location).
- **Connectivity**: Wi-Fi, Bluetooth, Zigbee, LoRaWAN or cellular carries the data.
- **Data processing**: the cloud or an edge device analyses the data and decides what to do.
- **User interface**: an app, dashboard or alert shows results and lets people control things.

#### Example: Smart Thermostat
- Its sensor reads 29 degrees in the room.
- It sends the value over Wi-Fi to the cloud.
- The cloud sees that you are 10 minutes from home (from your phone's location) and decides to cool the room.
- The air conditioner switches on, and your app shows "Cooling to 24 degrees".

#### Benefits
- Automation, remote monitoring, less waste (water, energy), and early warnings.

#### Challenges
- Security and privacy, many incompatible standards, battery life, and managing thousands of devices.""",
        "simple": """IoT means giving ordinary things a small "brain" and an internet connection so they can talk to each other and to you.

A normal fan only works when you press its button. A smart (IoT) fan can feel that the room is hot, tell your phone, and switch itself on.

The recipe is always: **sense** something, **send** it over the internet, **decide** what it means, and **act** or show it to you.

**In one line:** IoT is everyday objects that can sense, connect and act by themselves.""",
    },

    # ------------------------------------------------------------------
    # Logical Reasoning
    # ------------------------------------------------------------------
    "number_series": {
        "title": "Number Series (Find the Next Number)",
        "category": "Logical Reasoning",
        "patterns": [r"\bnumber\s+series\b", r"\bseries\s+(?:completion|questions?|problems?|puzzles?)\b",
                     r"\b(?:next|missing)\s+(?:number|term)\s+in\s+(?:the\s+|a\s+|this\s+)?(?:number\s+)?(?:series|sequence|pattern)\b",
                     r"\b2\s+6\s+12\s+20\s+30\b"],
        "detailed": """In a number series question you find the rule that builds the series, then apply it once more.

#### Step-by-Step Method
- Check the **differences** between neighbours (and the differences of those).
- Check **ratios** (multiplying or dividing by a fixed number).
- Look for **squares, cubes or primes**.
- Check whether **two series alternate** (odd and even positions follow different rules).

#### Worked Example 1: 2, 6, 12, 20, 30, ?
- Differences: 4, 6, 8, 10. They grow by 2, so the next difference is 12.
- Answer: 30 + 12 = **42**. (Also n x (n + 1): 1x2, 2x3, 3x4, 4x5, 5x6, 6x7 = 42.)

#### Worked Example 2: 3, 6, 12, 24, ?
- Each term is double the one before. Answer: **48**.

#### Worked Example 3: 1, 4, 9, 16, 25, ?
- Squares of 1, 2, 3, 4, 5. Answer: 6 x 6 = **36**.

#### Worked Example 4: 2, 3, 5, 7, 11, ?
- Prime numbers. Answer: **13**.

#### Worked Example 5: 1, 10, 2, 20, 3, 30, ?
- Two series alternate: 1, 2, 3 ... and 10, 20, 30 ... The next term is from the first series: **4**.""",
        "simple": """Look at how each number changes into the next one, like spotting a pattern in footsteps.

Example: 2, 6, 12, 20, 30, ?
- 2 to 6 is +4, 6 to 12 is +6, 12 to 20 is +8, 20 to 30 is +10.
- The jumps grow by 2 each time, so the next jump is +12.
- 30 + 12 = **42**.

If adding does not work, try multiplying (3, 6, 12, 24 doubles each time) or look for squares (1, 4, 9, 16).

**In one line:** find how each step changes, then take one more step.""",
    },
    "syllogism": {
        "title": "Syllogisms (Statements and Conclusions)",
        "category": "Logical Reasoning",
        "patterns": [r"\bsyllogisms?\b", r"\bstatements?\s+and\s+conclusions?\b"],
        "detailed": """In a syllogism you get statements (assumed true, even if odd) and must decide which conclusions **definitely** follow. The safest method is to draw Venn diagrams.

#### Standard Rules
- All A are B + All B are C: **All A are C** (definite).
- Some A are B + All B are C: **Some A are C** (definite).
- All A are B + Some B are C: **no definite conclusion** about A and C.
- All A are B + No B is C: **No A is C** (definite).
- "All A are B" also gives "Some B are A" (the reverse, with "some").

#### Worked Example 1
Statements: All cats are animals. All animals are living things.
- Conclusion I: All cats are living things. **Follows** (cats sit inside animals, which sit inside living things).
- Conclusion II: Some living things are cats. **Follows** (cats are part of living things).

#### Worked Example 2
Statements: All roses are flowers. Some flowers fade quickly.
- Conclusion: Some roses fade quickly. **Does not follow**. The flowers that fade quickly could all be non-roses, so it is possible but not certain.

#### Tip
- Try to draw a diagram where the conclusion is **false** while the statements stay true. If you can, the conclusion does not follow.""",
        "simple": """Think of each group as a circle, and put circles inside each other.

"All cats are animals" means the cat circle sits inside the animal circle. "All animals are living things" puts the animal circle inside the living-things circle. So cats are definitely inside living things: **all cats are living things**.

But "All roses are flowers" and "Some flowers fade quickly" does not tell us roses fade quickly. The fast-fading flowers might be other flowers, not roses.

**In one line:** accept a conclusion only if it must be true, not just could be true.""",
    },
    "blood_relations": {
        "title": "Blood Relations",
        "category": "Logical Reasoning",
        "patterns": [r"\bblood\s+relations?(?:hips?)?\b", r"\bfamily\s+(?:relation|tree)\s+(?:puzzles?|questions?|problems?)\b",
                     r"\bonly\s+daughter\s+of\s+my\s+mother\b"],
        "detailed": """Blood relation questions describe family links in words; the trick is to draw a small family tree as you read.

#### Method
- Draw generations as levels (grandparents on top, children below).
- Use + for male and - for female, a horizontal line for siblings and a vertical line for parent and child.
- Decode one phrase at a time, starting from the end ("my mother's only daughter" means first find "my mother").

#### Worked Example 1
Pointing to a man, a woman says: "His mother is the only daughter of my mother."
- "The only daughter of my mother" is the woman herself.
- So the man's mother is the woman. The man is her **son**.

#### Worked Example 2
A is B's brother. C is A's father. D is C's sister. How is D related to B?
- A and B are siblings, so C is the father of both.
- D is C's sister, so D is the sister of B's father.
- D is B's **aunt** (father's sister).

#### Useful Relations
- Father's or mother's brother: uncle. Father's or mother's sister: aunt.
- Brother's or sister's son: nephew; daughter: niece.
- Mother's or father's only son, when the speaker is male: the speaker himself.""",
        "simple": """Draw it as a family tree instead of keeping it in your head.

Example: a woman points to a man and says "His mother is the only daughter of my mother."
- Who is the only daughter of her mother? The woman herself.
- So she is the man's mother, and he is her **son**.

Second example: A is B's brother, C is A's father, D is C's sister. C is B's father too, and D is the father's sister, so D is B's **aunt**.

**In one line:** break the sentence into small steps and draw each link.""",
    },
    "clock_angle": {
        "title": "Clock Angle Problems",
        "category": "Logical Reasoning",
        "patterns": [r"\bclock\s+angles?\b", r"\bangle\s+between\s+(?:the\s+)?(?:hour|minute|hands?|clock)\b",
                     r"\bclock\s+(?:problems?|puzzles?|questions?|reasoning)\b",
                     r"\bhands?\s+of\s+(?:a|the)\s+clock\b"],
        "detailed": """Clock angle questions ask for the angle between the hour and minute hands at a given time.

#### The Speeds
- Minute hand: 360 degrees in 60 minutes = **6 degrees per minute**.
- Hour hand: 360 degrees in 12 hours = 30 degrees per hour = **0.5 degrees per minute**.

#### Formula
- **Angle = | 30 x H - 5.5 x M |** (H = hour, M = minutes)
- If the result is more than 180, subtract it from 360 to get the smaller angle.

#### Worked Example 1: 3:15
- | 30 x 3 - 5.5 x 15 | = | 90 - 82.5 | = **7.5 degrees**
- Many people answer 0, but the hour hand has moved a quarter of the way from 3 to 4.

#### Worked Example 2: 2:30
- | 60 - 165 | = **105 degrees**

#### Worked Example 3: 9:00
- | 270 - 0 | = 270, so the smaller angle is 360 - 270 = **90 degrees**

#### Related Facts
- The hands overlap every 65 5/11 minutes: **11 times in 12 hours**, 22 times a day.
- They are in a straight line (180 degrees apart) 11 times in 12 hours too.""",
        "simple": """The minute hand moves 6 degrees every minute. The hour hand is slow: it moves only half a degree every minute.

Take 3:15. The minute hand points at 3. But the hour hand is not exactly on 3; in 15 minutes it has crept forward 15 x 0.5 = 7.5 degrees. So the gap is **7.5 degrees**, not 0.

Shortcut: angle = 30 x hour - 5.5 x minutes (ignore the minus sign; if it is over 180, take 360 minus it).

**In one line:** remember the hour hand keeps moving too.""",
    },
    "direction_sense": {
        "title": "Direction Sense Problems",
        "category": "Logical Reasoning",
        "patterns": [r"\bdirection\s+(?:sense|problems?|questions?|puzzles?|reasoning)\b",
                     r"\bwalks?\s+\d+\s*(?:km|m|meters?|metres?|kilometers?|kilometres?)\s+(?:towards?\s+)?(?:the\s+)?(?:north|south|east|west)\b"],
        "detailed": """Direction sense questions describe a path of turns and distances; you track the direction faced and the final position.

#### Rules
- Draw North at the top, East right, South bottom, West left.
- A **right** turn is clockwise (North to East, East to South ...).
- A **left** turn is anticlockwise (North to West, West to South ...).
- Use Pythagoras for the straight-line distance: distance = square root of (x x x + y x y).

#### Worked Example 1
Ravi walks 4 km North, turns right and walks 3 km. How far is he from the start, and in which direction?
- Turning right from North means facing East.
- He is 4 km North and 3 km East of the start.
- Distance = square root of (16 + 9) = **5 km**, towards the **North-East**.

#### Worked Example 2
A man faces North, turns 90 degrees right, then 180 degrees, then 90 degrees left. Which way does he face?
- North, right 90: **East**.
- 180 turn: **West**.
- Left 90 from West: **South**. Answer: **South**.

#### Tips
- Shadows: at sunrise the sun is in the East, so shadows fall to the West; at sunset they fall to the East.""",
        "simple": """Draw it on paper as you read. Up is North, right is East.

Example: Ravi walks 4 km up (North), turns right (now facing East) and walks 3 km. He has made an L shape. The straight line back to the start is the long side of a 3-4-5 triangle, so he is **5 km away, towards the North-East**.

For turns: right means clockwise, left means anticlockwise.

**In one line:** draw every step, then measure from start to finish.""",
    },
    "coding_decoding": {
        "title": "Coding and Decoding",
        "category": "Logical Reasoning",
        "patterns": [r"\bcoding\s+(?:and\s+)?decoding\b", r"\bletter\s+coding\b",
                     r"\bif\s+\w+\s+is\s+(?:written|coded)\s+as\b"],
        "detailed": """In coding-decoding questions a word is turned into a code by a hidden rule; you find the rule and apply it to a new word.

#### Common Rules
- **Letter shift**: each letter moves forward or back by a fixed number (+1, -2 ...).
- **Reverse alphabet**: A and Z swap, B and Y swap ... (the positions add up to 27).
- **Letter positions as numbers**: A = 1, B = 2, ... Z = 26, sometimes summed.
- **Reordering**: letters reversed or swapped in pairs.

#### Worked Example 1: Letter Shift
If APPLE is coded as BQQMF, how is MANGO coded?
- A to B, P to Q, P to Q, L to M, E to F: every letter moves **+1**.
- MANGO: M to N, A to B, N to O, G to H, O to P = **NBOHP**.

#### Worked Example 2: Reverse Alphabet
How is DOG coded if each letter is replaced by its opposite letter (A to Z, B to Y)?
- Opposite position = 27 - position.
- D (4) to 23 = W, O (15) to 12 = L, G (7) to 20 = T. Answer: **WLT**.

#### Worked Example 3: Number Sum
If CAT = 24 (3 + 1 + 20), what is DOG?
- D = 4, O = 15, G = 7. Total = **26**.

#### Tip
- Memorise the positions E = 5, J = 10, O = 15, T = 20, Y = 25 ("EJOTY") to count quickly.""",
        "simple": """It is like a secret message game. Compare the word with its code letter by letter to find the trick.

Example: APPLE becomes BQQMF. A became B, P became Q... every letter moved one step forward in the alphabet. So MANGO becomes **NBOHP**.

Another common trick: count letters as numbers (A = 1, B = 2 ...). If CAT = 3 + 1 + 20 = 24, then DOG = 4 + 15 + 7 = **26**.

**In one line:** compare letter by letter, find the rule, then reuse it.""",
    },
    "knights_and_knaves": {
        "title": "Truth-Teller and Liar Puzzles (Knights and Knaves)",
        "category": "Logical Reasoning",
        "patterns": [r"\bknights?\s+and\s+knaves?\b", r"\btruth\s*[- ]?tellers?\s+and\s+liars?\b",
                     r"\b(?:liar|truth\s*teller)\s+(?:puzzles?|riddles?|problems?)\b", r"\bone\s+always\s+lies\b",
                     r"\btwo\s+(?:doors|guards)\s+(?:puzzle|riddle)\b"],
        "detailed": """On the island, **knights always tell the truth** and **knaves always lie**. Solve by assuming a person is one type and checking for a contradiction.

#### Worked Example 1
A says: "We are both knaves." What are A and B?
- Suppose A is a knight. Then the statement is true, so A would be a knave. **Contradiction**.
- So A is a **knave**, and the statement is false.
- "Both are knaves" is false, but A is a knave, so B must be a **knight**.

#### Worked Example 2: The Two Guards
Two doors: one to freedom, one to danger. One guard always lies, one always tells the truth, and you do not know which is which. You may ask one question to one guard.
- Ask either guard: **"If I asked the other guard which door leads to freedom, what would he say?"**
- Then take the **opposite** door.
- Why it works: the answer always passes through exactly one lie.
  - Ask the truth-teller: he truthfully reports the liar's wrong answer.
  - Ask the liar: he lies about the truth-teller's right answer.
  - Either way you hear the wrong door.

#### Method
- List the possible cases (2 people means 4 cases).
- Throw out every case that creates a contradiction; what remains is the answer.""",
        "simple": """Pretend, then check. Guess that someone tells the truth and see if their words make sense.

Example: A says "We are both liars."
- If A told the truth, A would be a liar, which is impossible.
- So A is lying. Since "both are liars" is false and A is a liar, B must be the honest one.

For the famous two-guards puzzle, ask either guard "What would the other guard say is the safe door?" and go through the other door. The answer always contains exactly one lie, so it always points the wrong way.

**In one line:** assume, check for a contradiction, and keep what survives.""",
    },
    "water_jug": {
        "title": "Water Jug Puzzle (Measure 4 Litres with 3 L and 5 L Jugs)",
        "category": "Logical Reasoning",
        "patterns": [r"\bwater\s+jugs?\b", r"\bjugs?\s+(?:problem|puzzle|riddle)\b",
                     r"\b(?:3|three)\s*(?:litres?|liters?|l|gallons?)\s+and\s+(?:a\s+)?(?:5|five)\s*(?:litres?|liters?|l|gallons?)\b"],
        "detailed": """You have a 3-litre jug and a 5-litre jug with no markings, and unlimited water. Measure exactly 4 litres.

#### Solution (jug contents shown as 3L jug, 5L jug)
- Step 1: Fill the 5L jug: (0, 5)
- Step 2: Pour from the 5L into the 3L until it is full: (3, 2)
- Step 3: Empty the 3L jug: (0, 2)
- Step 4: Pour the 2 litres into the 3L jug: (2, 0)
- Step 5: Fill the 5L jug again: (2, 5)
- Step 6: Pour from the 5L into the 3L; it only has room for 1 litre: (3, **4**)
- The 5L jug now holds exactly **4 litres**.

#### Why It Works
- Every pour moves water in amounts that are combinations of 3 and 5.
- 4 = 5 + 5 - 3 - 3: the 5L jug was filled twice and the 3L jug was emptied twice (the last 3 litres stay in the small jug).

#### General Rule
- With jugs of size a and b you can measure any amount that is a **multiple of gcd(a, b)** and not bigger than the larger jug.
- gcd(3, 5) = 1, so every whole amount from 1 to 5 litres is possible. With 4L and 6L jugs (gcd 2), 3 litres is impossible.""",
        "simple": """The trick is to use the small jug to "cut off" water from the big one.

1. Fill the 5-litre jug.
2. Pour from it into the 3-litre jug until full. 2 litres stay in the big jug.
3. Empty the small jug and pour those 2 litres into it.
4. Fill the big jug again (5 litres).
5. Top up the small jug; it needs only 1 more litre.
6. The big jug now has 5 - 1 = **4 litres**.

**In one line:** fill, pour, empty, repeat until the leftover is what you need.""",
    },
    "odd_ball_weighing": {
        "title": "Find the Heavier Ball with a Balance (9 Balls, 2 Weighings)",
        "category": "Logical Reasoning",
        "patterns": [r"\b(?:odd|heavy|heavier|lighter|fake|counterfeit|defective)\s+(?:ball|coin)s?\b",
                     r"\b(?:8|9|eight|nine)\s+(?:balls|coins)\b", r"\bbalance\s+(?:scale\s+)?(?:puzzle|problem)\b",
                     r"\bminimum\s+(?:number\s+of\s+)?weighings?\b"],
        "detailed": """Nine balls look identical, but one is slightly heavier. Using a balance scale only twice, find the heavy ball.

#### Solution
- Split the balls into three groups of 3: A, B and C.
- **Weighing 1**: put A on the left and B on the right.
  - Left side heavier: the heavy ball is in A.
  - Right side heavier: it is in B.
  - Balanced: it is in C (the group you did not weigh).
- **Weighing 2**: take the 3 suspect balls. Put one on each side and keep one aside.
  - One side heavier: that is the heavy ball.
  - Balanced: the ball kept aside is the heavy one.

#### Why 2 Weighings Are Enough
- A balance has **3 outcomes** (left, right, equal), so each weighing can cut the suspects to one third.
- Two weighings separate 3 x 3 = **9** possibilities.
- Rule: the minimum number of weighings for n balls (one known to be heavier) is the smallest k with 3^k >= n. For 27 balls that is 3 weighings.

#### Same Idea with 8 Balls
- Groups of 3, 3 and 2. If the 3s balance, weigh the two remaining balls against each other.""",
        "simple": """Do not weigh balls in pairs. Weigh them in three groups, because a balance gives three answers: left heavy, right heavy, or equal.

1. Make 3 groups of 3. Weigh group 1 against group 2. If one side drops, the heavy ball is there. If they balance, it is in group 3.
2. Take those 3 balls. Weigh one against another. The side that drops has the heavy ball. If they balance, it is the third ball.

Two weighings, done.

**In one line:** split into three each time, because the scale gives three answers.""",
    },
    "calendar_problems": {
        "title": "Calendar Problems (Find the Day of the Week)",
        "category": "Logical Reasoning",
        "patterns": [r"\bcalendar\s+(?:problems?|questions?|puzzles?|reasoning)\b", r"\bodd\s+days?\b",
                     r"\bwhat\s+day\s+of\s+the\s+week\s+(?:was|will\s+be)\b", r"\bday\s+of\s+the\s+week\s+(?:on|for)\s+\d",
                     r"\bleap\s+years?\b"],
        "detailed": """Calendar questions are solved with **odd days**: the days left over after removing complete weeks.

#### Key Facts
- An ordinary year has 365 days = 52 weeks + **1 odd day**.
- A leap year has 366 days = 52 weeks + **2 odd days**.
- **Leap year rule**: divisible by 4, except century years, which must be divisible by 400. So 2024 and 2000 are leap years; 1900 is not.
- Moving forward by k odd days moves the weekday forward by k.

#### Worked Example 1
If 1 January 2024 is a Monday, what day is 1 March 2024?
- Days from 1 Jan to 1 Mar: 31 (January) + 29 (February, since 2024 is a leap year) = 60.
- 60 divided by 7 leaves a remainder of **4**.
- Monday + 4 days = **Friday**.

#### Worked Example 2
15 August 2023 was a Tuesday. What day was 15 August 2024?
- The year in between includes 29 February 2024, so it has 366 days = 2 odd days.
- Tuesday + 2 = **Thursday**.

#### Shortcut
- The same date moves forward 1 weekday after an ordinary year and 2 after a leap year (if the period includes 29 February).""",
        "simple": """Weeks repeat every 7 days, so only the leftover days matter.

Example: 1 January 2024 is a Monday. What day is 1 March 2024?
- January has 31 days and February 2024 has 29 (leap year). That is 60 days.
- 60 days = 8 full weeks + 4 extra days.
- Full weeks bring you back to Monday, and 4 extra days move you to **Friday**.

**In one line:** count the days, remove full weeks, and move forward by what is left.""",
    },
}

# Reasoning topics (src/reasoning.py) go first so their specific patterns, such as "12 coins",
# win over the broader ones here. Every topic then gets its "why" proof.
THEORY_TOPICS = {**REASONING_TOPICS, **THEORY_TOPICS}
for _key, _why in THEORY_WHY.items():
    THEORY_TOPICS[_key]["why"] = _why


def _normalize(text: str) -> str:
    """Lowercase, drop apostrophes ("ohm's" -> "ohms"), and turn other punctuation into spaces."""
    t = text.lower().replace("\u2019", "'")
    t = re.sub(r"'", "", t)
    t = re.sub(r"[^a-z0-9=+\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def detect_theory_topic(text: str) -> Optional[str]:
    """Returns the theory topic key that matches the question, or None."""
    if not text:
        return None
    q = _normalize(text)
    if not q:
        return None
    for key, topic in THEORY_TOPICS.items():
        if any(re.search(p, q) for p in topic.get("exclude", ())):
            continue
        if any(re.search(p, q) for p in topic["patterns"]):
            return key
    return None


def detect_theory_answer(text: str) -> Optional[str]:
    """Recognises an answer this module produced (it starts with '### <title>'), so follow-ups find their topic."""
    first = (text or "").lstrip().split("\n", 1)[0].strip()
    for key, topic in THEORY_TOPICS.items():
        title = topic["title"]
        # Also "### <title>: <section>" headings from conversation follow-ups (src/conversation.py).
        if first in (f"### {title}", f"### Why It Works: {title}") or first.startswith(f"### {title}: "):
            return key
    return None


# Follow-ups meaning "I did not get it, explain again more simply".
SIMPLER_REQUEST = re.compile(
    r"^(?:please\s+)?(?:simplify|simpler|make\s+it\s+(?:simpler|easier|simple)|explain\s+(?:it\s+|this\s+|that\s+)?"
    r"(?:simpler|simply|more\s+simply|again|in\s+(?:a\s+)?simple(?:r)?\s+(?:way|words|terms|english|language))|"
    r"in\s+simple(?:r)?\s+(?:words|terms|english)|i\s+(?:do\s+not|don'?t|did\s+not|didn'?t|still\s+don'?t)\s+(?:understand|get\s+it)|"
    r"not\s+clear|(?:it\s+is|its|it'?s)\s+not\s+clear|still\s+(?:confused|not\s+clear)|i\s*(?:am|'m)\s+confused|"
    r"too\s+(?:hard|difficult|complicated)|easier|eli5|explain\s+like\s+i'?m\s+(?:5|five)|can\s+you\s+simplify|simpler\s+version)\b",
    re.I,
)


def is_simpler_request(text: str) -> bool:
    return bool(SIMPLER_REQUEST.search((text or "").strip()))


def synthesize_theory(key: str) -> Optional[str]:
    topic = THEORY_TOPICS.get(key)
    if not topic:
        return None
    return (
        f"### {topic['title']}\n"
        f"**{topic['category']}**\n\n"
        f"{topic['detailed'].strip()}\n"
    )


def synthesize_theory_simple(key: str) -> Optional[str]:
    topic = THEORY_TOPICS.get(key)
    if not topic:
        return None
    return (
        f"### {topic['title']}: Simple Explanation\n\n"
        f"{topic['simple'].strip()}\n"
    )


def synthesize_theory_why(key: str) -> Optional[str]:
    """The proof or logical argument behind a theory answer, for "why?" follow-ups."""
    topic = THEORY_TOPICS.get(key)
    if not topic or not topic.get("why"):
        return None
    return f"### Why It Works: {topic['title']}\n\n{topic['why'].strip()}\n"

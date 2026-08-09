#!/usr/bin/env python3
"""
Generate the fully production-ready, fact-checked, metadata-rich Stage 4 Shot Plan.
Includes Camera Motion, In/Out Transitions, Visual Continuity, and Scientifically Fact-Checked HUDs.
"""
import json
from pathlib import Path

PROD_DIR = Path(__file__).resolve().parent / "production" / "ocean_friend_vi"
TIMELINE_JSON = PROD_DIR / "timeline_transcript_vi.json"
OUTPUT_MD = PROD_DIR / "shot_plan_stage4.md"
OUTPUT_JSON = PROD_DIR / "shot_plan_stage4_rich.json"

data = json.loads(TIMELINE_JSON.read_text(encoding="utf-8"))
shots = data["shots"]

# 54 production-grade shots with rich edit metadata and fact-checked scientific HUDs
ENHANCED_SHOTS = [
    # SHOT_01
    {
        "action": "3D Earth globe rotates rapidly from space; camera plunges through clouds from orbit into the vast blue South Pacific void where a single isolated human figure is dropped.",
        "start_frame": "Orbit view of Earth with glowing South Pacific marker",
        "end_frame": "Tiny human figure dropping into boundless deep blue expanse",
        "camera": "Rapid continuous zoom-in plunge from orbit to surface level",
        "transition_in": "fade_in_from_black",
        "transition_out": "whip_zoom",
        "continuity_prev": "None (Intro start)",
        "continuity_next": "SHOT_02 ocean surface level",
        "graphic": "DISTANCE TO LAND: 2,700 KM | 72-HOUR TIMELINE",
        "sfx": "Deep space drone -> Fast whoosh descent -> Low underwater boom"
    },
    # SHOT_02
    {
        "action": "Ocean surface wide shot: An orange marine lifebuoy floats alone amidst endless azure swells with bold kinetic title landing on water.",
        "start_frame": "Camera skimming wave crests at water level",
        "end_frame": "Static lifebuoy centered in frame with title card locked",
        "camera": "Slow forward tracking push through undulating swells",
        "transition_in": "match_cut (falling to water)",
        "transition_out": "pan_right",
        "continuity_prev": "SHOT_01 impact into ocean",
        "continuity_next": "SHOT_03 radar mapping overview",
        "graphic": "POINT NEMO // OCEANIC POLE OF INACCESSIBILITY",
        "sfx": "Ocean surface wind + Water splash"
    },
    # SHOT_03
    {
        "action": "Radar map interface expands a 2,688 km radius circle showing three distant uninhabited islands (Ducie, Maher, Motu Nui).",
        "start_frame": "Top-down schematic map centered on Point Nemo marker",
        "end_frame": "Outer boundary rings lock onto 3 isolated island pins",
        "camera": "Static overhead cartographic display with pulsing radar beam",
        "transition_in": "hard_cut",
        "transition_out": "match_cut_center",
        "continuity_prev": "SHOT_02 Point Nemo location",
        "continuity_next": "SHOT_04 vertical scale transition",
        "graphic": "RADIAL ISOLATION: 2,688 KM (DUCIE / MAHER / MOTU NUI)",
        "sfx": "Radar ping chime + Electronic sweep"
    },
    # SHOT_04: REFINED SCALE VISUALIZATION
    {
        "action": "Dynamic 3D scale visualization: Horizontal axis stretches 2,700 km to land, then camera pivots 90° vertically to reveal the 400 km vertical distance to orbit.",
        "start_frame": "Horizontal line showing 2,700 km span across ocean map",
        "end_frame": "Vertical coordinate axis pointing up into atmosphere (400 km)",
        "camera": "90° perspective pivot from horizontal plane to vertical axis",
        "transition_in": "match_cut",
        "transition_out": "smooth_tilt_up",
        "continuity_prev": "SHOT_03 2,688 km radius",
        "continuity_next": "SHOT_05 ISS orbit pass",
        "graphic": "SCALE RATIO: 2,700 KM (HORIZONTAL) vs 400 KM (VERTICAL)",
        "sfx": "High-frequency ascending riser + Axis lock click"
    },
    # SHOT_05
    {
        "action": "Orbital tracking shot: ISS space station gliding silently across starfield at 400 km altitude directly above the ocean spot.",
        "start_frame": "ISS solar panels entering frame top-left",
        "end_frame": "ISS directly centered over dark curve of Earth below",
        "camera": "Slow horizontal tracking pan alongside ISS in low Earth orbit",
        "transition_in": "match_cut_up",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_04 vertical axis to space",
        "continuity_next": "SHOT_06 ratio comparison HUD",
        "graphic": "ISS ORBIT ALTITUDE: ~408 KM OVERHEAD",
        "sfx": "Space radio static + Low orbital hum"
    },
    # SHOT_06
    {
        "action": "Split-screen comparison HUD: Left column shows Astronauts at 400 km, Right column shows Land at 2,700 km, highlighting the 6.75x ratio multiplier.",
        "start_frame": "Split screen bars with zero values",
        "end_frame": "Left bar locks at 400km with '6.75X CLOSER' badge flashing",
        "camera": "Static motion graphic layout with kinetic digital readout",
        "transition_in": "dissolve_150ms",
        "transition_out": "whip_pan_down",
        "continuity_prev": "SHOT_05 ISS orbital view",
        "continuity_next": "SHOT_07 return to ocean surface",
        "graphic": "PROXIMITY MULTIPLIER: ASTRONAUTS ARE 6.75X CLOSER THAN LAND",
        "sfx": "Data calculation tick + Affirmative chime"
    },
    # SHOT_07
    {
        "action": "Medium shot: The friend floating securely inside a standard orange marine lifebuoy with gentle ocean swells.",
        "start_frame": "Friend sitting upright in lifebuoy looking around",
        "end_frame": "Resting arms on buoy collar in relaxed posture",
        "camera": "Gentle floating camera movement matching sea swell frequency",
        "transition_in": "hard_cut",
        "transition_out": "cross_dissolve",
        "continuity_prev": "SHOT_06 return to earth reality",
        "continuity_next": "SHOT_08 comedic expectation",
        "graphic": "SOLITARY SURVIVAL PROTOCOL // LIFEBUOY DEPLOYED",
        "sfx": "Water ripple + Buoy creak"
    },
    # SHOT_08
    {
        "action": "Comic daydream bubble pops up over friend's head showing sunbathing with sunglasses and a coconut cocktail.",
        "start_frame": "Pastel-colored daydream bubble expanding above head",
        "end_frame": "Full resort vacation scene glowing inside dream bubble",
        "camera": "Static medium shot with animated overlay bubble",
        "transition_in": "pop_in",
        "transition_out": "instant_burst",
        "continuity_prev": "SHOT_07 relaxed friend",
        "continuity_next": "SHOT_09 reality burst",
        "graphic": "COGNITIVE EXPECTATION: RESORT VACATION [FALSE]",
        "sfx": "Dreamy tropical harp -> Sudden comedic vinyl scratch"
    },
    # SHOT_09
    {
        "action": "Daydream bubble abruptly bursts into cold ocean mist; sky turns slate grey and friend's smile drops instantly.",
        "start_frame": "Bubble popping into water droplets",
        "end_frame": "Friend's cold, stark reality in overcast ocean",
        "camera": "Quick zoom-in on friend's startled face",
        "transition_in": "hard_cut",
        "transition_out": "fast_zoom",
        "continuity_prev": "SHOT_08 daydream bubble",
        "continuity_next": "SHOT_10 thermodynamics law",
        "graphic": "REALITY CHECK // ZERO LUXURY",
        "sfx": "Bubble pop + Harsh bass drop"
    },
    # SHOT_10
    {
        "action": "Cinematic text overlay with glowing physics formula for conductive heat loss (Q = k*A*dT/dx) appearing over ocean waves.",
        "start_frame": "Dark stormy ocean surface",
        "end_frame": "Glowing physics equation burning into wave crests",
        "camera": "Slow cinematic tracking push-in through water surface",
        "transition_in": "match_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_09 reality check",
        "continuity_next": "SHOT_11 heat conduction bar graph",
        "graphic": "ENEMY #1: LAWS OF THERMODYNAMICS (HEAT DISSIPATION)",
        "sfx": "Metallic slam + Electrical hum"
    },
    # SHOT_11
    {
        "action": "Comparative thermal conductivity infographic: Air (1x) vs Water (24x) bar shooting straight to the top of screen.",
        "start_frame": "Side-by-side empty bar containers",
        "end_frame": "Water bar maxes out at 24x value with warning pulse",
        "camera": "Static motion graphic HUD layout",
        "transition_in": "hard_cut",
        "transition_out": "dissolve_150ms",
        "continuity_prev": "SHOT_10 thermodynamics formula",
        "continuity_next": "SHOT_12 thermal camera drain",
        "graphic": "THERMAL CONDUCTIVITY: WATER (0.58 W/m·K) = 24X AIR (0.024 W/m·K)",
        "sfx": "Rapid gauge ascending sound + Peak bell"
    },
    # SHOT_12
    {
        "action": "Thermal camera visualization: Brilliant red/orange body heat rapidly draining away into the surrounding dark blue water.",
        "start_frame": "Body glowing bright red/orange at 37°C",
        "end_frame": "Body color cools to cyan/blue as heat plumes disperse",
        "camera": "Medium thermal imaging shot with floating temperature cursor",
        "transition_in": "match_cut (thermal filter on)",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_11 24x heat transfer",
        "continuity_next": "SHOT_13 temperature threshold",
        "graphic": "RATE OF CORE CALORIC HEAT EXTRACTION: CRITICAL",
        "sfx": "Thermal sensor beep + Sucking air sound"
    },
    # SHOT_13: FACT-CHECKED HYPOTHERMIA
    {
        "action": "HUD clock ticks to 30:00; temperature gauge shows 15–18°C water; red warning beacons flash in brain silhouette as mild hypothermia initiates.",
        "start_frame": "Clock at 00:00 ramping up to 30:00",
        "end_frame": "Core temp drops below 35°C; Red Alert warning locks",
        "camera": "Static medical HUD with pulsing vital sign readouts",
        "transition_in": "hard_cut",
        "transition_out": "smooth_push_in",
        "continuity_prev": "SHOT_12 heat drain",
        "continuity_next": "SHOT_14 vasoconstriction anatomy",
        "graphic": "IMMERSION HYPOTHERMIA: 15–18°C | CORE TEMP < 35°C | TIME: 30 MINS",
        "sfx": "Digital timer countdown + Warning siren"
    },
    # SHOT_14
    {
        "action": "Anatomical vascular animation: Blood vessels in arms and legs violently constrict, clamping peripheral flow to protect heart and brain.",
        "start_frame": "Full circulatory system active with red vessels",
        "end_frame": "Limb vessels turn grey/blue; core aorta glows intense red",
        "camera": "Slow rotating 3D anatomical cutaway",
        "transition_in": "dissolve_150ms",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_13 hypothermia alert",
        "continuity_next": "SHOT_15 facial reaction",
        "graphic": "PERIPHERAL VASOCONSTRICTION // CORE ORGAN DEFENSE",
        "sfx": "Heartbeat pulse accelerates + Vascular clamp sound"
    },
    # SHOT_15
    {
        "action": "Camera zooms tightly into the friend's stiffening face with frostbitten pale lips and wide shivering eyes.",
        "start_frame": "Medium close-up of friend in lifebuoy",
        "end_frame": "Extreme close-up on shivering lips and frozen jaw",
        "camera": "Rapid punch-in zoom onto face",
        "transition_in": "fast_zoom",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_14 vascular constriction",
        "continuity_next": "SHOT_16 frozen limbs",
        "graphic": "COLD INCAPACITATION IN PROGRESS",
        "sfx": "Tension riser chord + Shivering breath"
    },
    # SHOT_16
    {
        "action": "Close-up of rigid blueish hands frozen onto the lifebuoy ropes; muscle twitching ceases as rigidity sets in.",
        "start_frame": "Fingers struggling to maintain grip",
        "end_frame": "Hands fully stiffened and locked in place like wood",
        "camera": "Macro shot tilting across frozen knuckles",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_15 stiffening face",
        "continuity_next": "SHOT_17 failed swim attempt",
        "graphic": "MUSCLE RIGIDITY // LOSS OF FINE MOTOR CONTROL",
        "sfx": "Ice freezing crackle + Stiff wood knock"
    },
    # SHOT_17
    {
        "action": "Subject attempts to paddle arm in water; limb remains heavy and unresponsive, creating only weak sluggish ripples.",
        "start_frame": "Shoulder attempting to lift frozen arm",
        "end_frame": "Arm sinking weakly back into water without propulsive force",
        "camera": "Side water-level view tracking weak hand splash",
        "transition_in": "match_cut",
        "transition_out": "cross_dissolve",
        "continuity_prev": "SHOT_16 rigid fingers",
        "continuity_next": "SHOT_18 day-to-night time-lapse",
        "graphic": "SWIMMING CAPACITY: 0% (COLD INCAPACITATION)",
        "sfx": "Heavy water drag + Frustrated sigh"
    },
    # SHOT_18: FACT-CHECKED SOLAR & WIND ENVIRONMENT
    {
        "action": "Time-lapse transition: Blazing scorching sun morphs into pitch-black freezing night with biting oceanic winds; throat anatomy glows parched orange.",
        "start_frame": "High UV daylight glare on water surface",
        "end_frame": "Sub-polar cold starry night with visible shivering breath",
        "camera": "Accelerated time-lapse orbit around floating buoy",
        "transition_in": "dissolve_time_lapse",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_17 motor failure",
        "continuity_next": "SHOT_19 POV endless ocean",
        "graphic": "HOUR 12: SOLAR UV EXPOSURE & HYPOTHERMIC WINDS // ACUTE THIRST",
        "sfx": "Wind gust howl + Throat dry gasp sound"
    },
    # SHOT_19
    {
        "action": "First-person POV shot: Looking down at sparkling, pristine blue ocean water stretching endlessly in 360 degrees.",
        "start_frame": "Eyes blinking against bright sun reflection on water",
        "end_frame": "Clear sparkling ripples reflecting azure sky",
        "camera": "First-person POV bobbing gently with sea waves",
        "transition_in": "hard_cut",
        "transition_out": "smooth_pan_down",
        "continuity_prev": "SHOT_18 acute thirst",
        "continuity_next": "SHOT_20 hand scooping water",
        "graphic": "COGNITIVE BIAS: SURROUNDED BY WATER // WATER SCARCITY PARADOX",
        "sfx": "Gentle wave lapping + Parched internal monologue echo"
    },
    # SHOT_20
    {
        "action": "Subject's trembling hand scoops a palm full of crystal clear seawater towards parched mouth.",
        "start_frame": "Hand dipping below water surface",
        "end_frame": "Cupped hand with dripping water hovering inches from lips",
        "camera": "Close-up following hand trajectory upwards",
        "transition_in": "match_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_19 POV sparkling sea",
        "continuity_next": "SHOT_21 death sentence stamp",
        "graphic": "\"JUST ONE SMALL SIP...?\"",
        "sfx": "Water dripping + Temptation chime"
    },
    # SHOT_21
    {
        "action": "Macro shot: Drop of seawater touches tongue; sudden red biohazard stamp 'BIOLOGICAL DEATH SENTENCE' slams across frame.",
        "start_frame": "Water droplet falling onto tongue in slow motion",
        "end_frame": "Bold red warning stamp locking with screen shake",
        "camera": "Extreme macro close-up -> Instant graphic slam",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_20 water at mouth",
        "continuity_next": "SHOT_22 salinity chemistry fact-check",
        "graphic": "BIOLOGICAL DEATH SENTENCE // OSMOTIC CRISIS INITIATED",
        "sfx": "Heavy judge gavel slam + Sub-bass rumble"
    },
    # SHOT_22: SCIENTIFICALLY FACT-CHECKED SALINITY & OSMOLARITY
    {
        "action": "Biochemical comparison infographic: Seawater vial (3.5% NaCl ~1,000 mOsm/L) vs Human Kidney max urine concentration capacity (~2.0% NaCl ~1,200 mOsm/L).",
        "start_frame": "Two laboratory glass tubes with chemical markers",
        "end_frame": "Clear disparity highlighted: Seawater exceeds renal excretion threshold",
        "camera": "Clean scientific infographic layout with scanning beam",
        "transition_in": "dissolve_150ms",
        "transition_out": "match_cut",
        "continuity_prev": "SHOT_21 death sentence stamp",
        "continuity_next": "SHOT_23 kidney reverse osmosis",
        "graphic": "SEAWATER SALINITY: ~3.5% (1,000 mOsm/L) vs RENAL MAX URINE OSMOLARITY: ~2.0% (1,200 mOsm/L)",
        "sfx": "Chemical analyzer scan + Electronic beep"
    },
    # SHOT_23
    {
        "action": "3D Kidney microscopic animation: Renal nephrons forced to pull pure water from surrounding healthy cells to dilute hypertonic sodium for excretion.",
        "start_frame": "Nephron tubule surrounded by hydrated cells",
        "end_frame": "Water molecules sucked out of cells into urinary collecting duct",
        "camera": "Slow push-in through cellular membrane into nephron lumen",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_22 salinity disparity",
        "continuity_next": "SHOT_24 cellular dehydration",
        "graphic": "REVERSE CELLULAR WATER SINK // OSMOTIC EXTRACTION OF BODY FLUID",
        "sfx": "Liquid suction drain + Mechanical pump strain"
    },
    # SHOT_24
    {
        "action": "Camera pushes sharply into a pulsing red blood cell rapidly crenating (shriveling) in hypertonic high-sodium plasma.",
        "start_frame": "Smooth biconcave red blood cell",
        "end_frame": "Shriveled spiky crenated erythrocyte",
        "camera": "Rapid microscopic zoom-in",
        "transition_in": "fast_zoom",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_23 cellular water loss",
        "continuity_next": "SHOT_25 dehydration gauge",
        "graphic": "THE OSMOTIC PARADOX: CELLULAR CRENATION",
        "sfx": "Fast zoom whoosh"
    },
    # SHOT_25
    {
        "action": "Hydration meter rapidly plummets into the deep red zone as saltwater intake counter increases, showing negative net fluid balance.",
        "start_frame": "Hydration meter at 60%",
        "end_frame": "Hydration drops to 15% (Critical Dehydration Zone)",
        "camera": "Static digital dial animation with shaking needle",
        "transition_in": "hard_cut",
        "transition_out": "dissolve_150ms",
        "continuity_prev": "SHOT_24 crenated cell",
        "continuity_next": "SHOT_26 brain neuron shrinkage",
        "graphic": "NET FLUID BALANCE: NEGATIVE // ACCELERATED DEHYDRATION",
        "sfx": "Warning alarm beep + Rapid gauge dropping sound"
    },
    # SHOT_26
    {
        "action": "Brain MRI cross-section: Cerebral cortex neurons shrinking from intracellular water loss and misfiring chaotic electric sparks.",
        "start_frame": "Healthy glowing brain neural network",
        "end_frame": "Shrunken neurons firing erratic yellow electrical glitches",
        "camera": "Slow 3D rotation around brain cortex model",
        "transition_in": "hard_cut",
        "transition_out": "dissolve_blur",
        "continuity_prev": "SHOT_25 dehydration meter",
        "continuity_next": "SHOT_27 hallucination montage",
        "graphic": "NEURONAL SHRINKAGE // ACUTE CEREBRAL DELIRIUM",
        "sfx": "Brainwave static noise + Electrical spark buzz"
    },
    # SHOT_27
    {
        "action": "Hallucination montage: Shimmering surreal mirages of a boba milk tea cup, family dinner table, and viewer waving appear above the sea mist.",
        "start_frame": "Foggy ocean surface shimmering with heat waves",
        "end_frame": "Mirage elements dissolving like smoke back into water vapor",
        "camera": "Dreamy fluid pan sweeping across three floating mirage icons",
        "transition_in": "dissolve_dreamy",
        "transition_out": "snap_cut",
        "continuity_prev": "SHOT_26 delirium onset",
        "continuity_next": "SHOT_28 wide ocean aerial",
        "graphic": "DELIRIOUS HALLUCINATIONS: FOOD / HOME / COMPANIONSHIP",
        "sfx": "Dreamy surreal shimmer -> Distorted echo laughter"
    },
    # SHOT_28
    {
        "action": "Camera pulls back sharply into an ultra-wide aerial shot revealing the staggering emptiness of the South Pacific gyre.",
        "start_frame": "Close view of lonely lifebuoy",
        "end_frame": "Wide shot where lifebuoy becomes an infinitesimal orange speck",
        "camera": "Rapid high-altitude crane pull-back straight up",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_27 mirage dissolve",
        "continuity_next": "SHOT_29 biological desert comparison",
        "graphic": "THE BIOLOGICAL IRONY: VAST YET EMPTY",
        "sfx": "Suspenseful string swell + Ocean wind"
    },
    # SHOT_29
    {
        "action": "Split-screen morph: Sahara desert sand dunes morphing seamlessly into the barren blue surface ripples of the open pelagic ocean.",
        "start_frame": "Golden Sahara dunes on left half, blue ocean on right half",
        "end_frame": "Both halves merge into uniform open ocean desert graphic",
        "camera": "Horizontal wiping transition across center axis",
        "transition_in": "split_wipe",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_28 vast empty sea",
        "continuity_next": "SHOT_30 oligotrophic nutrient scan",
        "graphic": "OPEN PELAGIC OCEAN = BIOLOGICAL DESERT (OLIGOTROPHIC GYRE)",
        "sfx": "Desert wind howl + Ocean swell blend"
    },
    # SHOT_30
    {
        "action": "Water column scan visual: Ocean water is ultra-clear sapphire due to near-zero chlorophyll and lack of plankton food web.",
        "start_frame": "Subsurface camera showing endless crystal clear blue beam",
        "end_frame": "Microscopic HUD displays Chlorophyll-a: <0.01 ug/L (Sterile)",
        "camera": "Slow underwater downward descent through clear water column",
        "transition_in": "hard_cut",
        "transition_out": "smooth_fade",
        "continuity_prev": "SHOT_29 biological desert",
        "continuity_next": "SHOT_31 ominous underwater plunge",
        "graphic": "SOUTH PACIFIC GYRE: OLIGOTROPHIC // CHLOROPHYLL-A: <0.01 ug/L",
        "sfx": "Submarine sonar scan + Water bubble hum"
    },
    # SHOT_31
    {
        "action": "Camera plunges into deep abyss below; background lighting transitions rapidly from bright sapphire blue to pitch black.",
        "start_frame": "Sunny blue water column at 5 meters",
        "end_frame": "Dark brooding twilight at 50 meters looking down into abyss",
        "camera": "Accelerated vertical downward dive into deep water",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_30 clear water",
        "continuity_next": "SHOT_32 floating oasis radar",
        "graphic": "DON'T CELEBRATE YET... THE PELAGIC TRAP",
        "sfx": "Deep underwater plunge + Low ominous drone"
    },
    # SHOT_32
    {
        "action": "Sonar radar view: The floating lifebuoy acts as a solitary beacon in the barren ocean, attracting roaming pelagic predators.",
        "start_frame": "Sonar sweep showing empty black screen",
        "end_frame": "Pulsing orange beacon at center with distant contact blips moving in",
        "camera": "Overhead green-tinted sonar radar display with rotating sweep",
        "transition_in": "radar_fade_in",
        "transition_out": "match_cut",
        "continuity_prev": "SHOT_31 dark abyss",
        "continuity_next": "SHOT_33 shark arrival",
        "graphic": "FLOATING OBJECT = PELAGIC OASIS (FAD EFFECT)",
        "sfx": "Radar ping pulses + Echoing sonar"
    },
    # SHOT_33
    {
        "action": "Cinematic underwater reveal: Massive Oceanic Whitetip Shark (Carcharhinus longimanus) glides in from dark blue haze with rounded white-tipped pectoral fins.",
        "start_frame": "Empty blue haze in deep water",
        "end_frame": "3-meter shark entering from right frame with broad white-tipped fins",
        "camera": "Slow cinematic side-tracking shot alongside shark profile",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_32 sonar blip",
        "continuity_next": "SHOT_34 hollywood myth debunk",
        "graphic": "OCEANIC WHITETIP SHARK // CARCHARHINUS LONGIMANUS",
        "sfx": "Jaws-inspired low cello sweep + Heavy water displacement"
    },
    # SHOT_34
    {
        "action": "Film strip effect cross-out: Over-dramatic Hollywood movie shark jumping out of water gets stamped with red 'HOLLYWOOD MYTH'.",
        "start_frame": "Over-dramatic movie poster visual of thrashing shark",
        "end_frame": "Red 'HOLLYWOOD MYTH / FALSE' stamp covers poster",
        "camera": "Static pop-culture critique card layout",
        "transition_in": "pop_in",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_33 real shark reveal",
        "continuity_next": "SHOT_35 calm predatory behavior",
        "graphic": "HOLLYWOOD FRENZY vs NATURE'S CALCULATED REALITY",
        "sfx": "Comic movie fanfare cut short + Loud buzzer"
    },
    # SHOT_35
    {
        "action": "Shark maintains slow, majestic gliding posture with unblinking black eyes, effortlessly cruising on long wing-like pectoral fins.",
        "start_frame": "Wide view of shark gliding effortlessly without tail flapping",
        "end_frame": "Close profile of calm unblinking shark eye",
        "camera": "Smooth steady cam matching shark's cruising velocity",
        "transition_in": "match_cut",
        "transition_out": "match_cut",
        "continuity_prev": "SHOT_34 myth debunk",
        "continuity_next": "SHOT_36 electro-receptor scan",
        "graphic": "BEHAVIOR: EXTREME PATIENCE // ENERGY-CONSERVING PREDATOR",
        "sfx": "Deep rhythmic sub-bass pulse"
    },
    # SHOT_36
    {
        "action": "3D wireframe animation: Shark swims in tightening concentric spiral beneath friend; cyan electro-magnetic field lines emit from snout pores (Ampullae of Lorenzini).",
        "start_frame": "Wide spiral path tracked in cyan 3D rings below buoy",
        "end_frame": "Close-up on snout pores glowing cyan, detecting human bio-electric field",
        "camera": "Orbiting 3D camera circling the helical hunting path",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_35 gliding posture",
        "continuity_next": "SHOT_37 shark eye looking up",
        "graphic": "AMPULLAE OF LORENZINI // BIO-ELECTRIC FIELD SCAN (<5 nV/cm)",
        "sfx": "Sonar spiral ping + Rapid tachycardia heartbeat (140 bpm)"
    },
    # SHOT_37
    {
        "action": "Extreme close-up of shark's black glassy eye reflecting the dangling legs of the human on surface against bright sunlight.",
        "start_frame": "Side profile of shark's dark pupil",
        "end_frame": "Reflection of human legs paddling gently on surface in pupil",
        "camera": "Macro shot slowly zooming into eye reflection",
        "transition_in": "slow_zoom",
        "transition_out": "match_cut",
        "continuity_prev": "SHOT_36 bio-electric scan",
        "continuity_next": "SHOT_38 human legs stopping",
        "graphic": "PREDATION PROTOCOL: OPPORTUNISTIC STRIKE WINDOW",
        "sfx": "Tension riser swell + Muffled water hum"
    },
    # SHOT_38
    {
        "action": "Human legs on surface slowly stop paddling from sheer exhaustion; shark ascends 1 meter closer in the water column.",
        "start_frame": "Legs weakly kicking in surface foam",
        "end_frame": "Legs hanging motionless in water; shark silhouette elevates below",
        "camera": "Underwater shot looking up at motionless legs from beneath",
        "transition_in": "hard_cut",
        "transition_out": "cross_dissolve",
        "continuity_prev": "SHOT_37 eye reflection",
        "continuity_next": "SHOT_39 day 3 timeline flip",
        "graphic": "KINETIC MOTION: CEASED // TARGET INCAPACITATED",
        "sfx": "Heartbeat fades to slow dull thud + Water stir"
    },
    # SHOT_39
    {
        "action": "Calendar flip graphic: 'DAY 3 - 48 TO 72 HOURS'; body vital signs HUD flashing amber across all physiological metrics.",
        "start_frame": "Calendar flipping through Day 1, Day 2 to Day 3",
        "end_frame": "Comprehensive medical HUD showing total physiological fatigue",
        "camera": "Static calendar interface with kinetic amber warnings",
        "transition_in": "hard_cut",
        "transition_out": "dissolve_150ms",
        "continuity_prev": "SHOT_38 shark closing in",
        "continuity_next": "SHOT_40 skin maceration diagram",
        "graphic": "HOUR 48–72: TOTAL PHYSIOLOGICAL COLLAPSE",
        "sfx": "Calendar page rip + System alarm tone"
    },
    # SHOT_40
    {
        "action": "Microscopic dermatological diagram: Hypertonic saltwater eroding and stripping away the skin's protective lipid barrier.",
        "start_frame": "Intact stratum corneum lipid bilayer",
        "end_frame": "Lipid bilayer broken apart with water swelling and cell detachment",
        "camera": "3D cross-sectional zoom into skin layers",
        "transition_in": "hard_cut",
        "transition_out": "match_cut",
        "continuity_prev": "SHOT_39 day 3 collapse",
        "continuity_next": "SHOT_41 skin irritation fact-check",
        "graphic": "MACERATION // STRATUM CORNEUM LIPID BARRIER DEGRADATION",
        "sfx": "Chemical breakdown sound + Sizzle"
    },
    # SHOT_41: FACT-CHECKED SKIN DAMAGE (NO "ACID" CLAIM)
    {
        "action": "Graphic medical illustration (safe/stylized): Salt crystals encrusting into cracked epidermal fissures with seawater splash irritation.",
        "start_frame": "Cracked dry epidermal surface with salt deposits",
        "end_frame": "Salt crystals causing intense localized nerve firing",
        "camera": "Macro surface view tilting across skin texture",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_40 lipid erosion",
        "continuity_next": "SHOT_42 visual sensory void",
        "graphic": "SEVERE SALTWATER IRRITATION // EPIDERMAL BARRIER DAMAGE",
        "sfx": "Stinging zap + Seawater splash sound"
    },
    # SHOT_42
    {
        "action": "Camera zooms into dilated pupil of the friend, reflecting a completely featureless, flat blue circle.",
        "start_frame": "Friend's exhausted hollow face",
        "end_frame": "Extreme macro of dilated pupil reflecting only empty blue",
        "camera": "Punch-in zoom into eye pupil",
        "transition_in": "slow_zoom",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_41 skin sting",
        "continuity_next": "SHOT_43 360 horizon void",
        "graphic": "PSYCHOLOGICAL BREAKDOWN: SENSORY DEPRIVATION VOID",
        "sfx": "Muffled ringing tinnitus tone"
    },
    # SHOT_43
    {
        "action": "High-altitude 360-degree drone panoramic spin: Razor-sharp horizontal line dividing infinite sky and sea with zero landmarks.",
        "start_frame": "Drone facing North on razor-flat sea line",
        "end_frame": "Continuous 360° rotation returning to identical flat horizon",
        "camera": "Continuous 360-degree high-speed panoramic drone spin",
        "transition_in": "hard_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_42 featureless reflection",
        "continuity_next": "SHOT_44 spatial disorientation",
        "graphic": "360° INFINITE FLAT HORIZON // ZERO LANDMARKS IN ALL DIRECTIONS",
        "sfx": "Desolate open ocean wind gale"
    },
    # SHOT_44
    {
        "action": "Visual simulation of spatial disorientation: Spatial grid wires disintegrate into floating particles as brain orientation map crashes.",
        "start_frame": "Structured 3D spatial grid wireframe overlaying ocean",
        "end_frame": "Grid lines shatter and dissolve into digital static",
        "camera": "Floating disoriented camera wobbling without horizon lock",
        "transition_in": "glitch_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_43 360 void",
        "continuity_next": "SHOT_45 spinning compass",
        "graphic": "SENSORY DEPRIVATION // VESTIBULAR & SPATIAL MATRIX CRASH",
        "sfx": "Digital glitch sound + Low frequency disorientation sweep"
    },
    # SHOT_45
    {
        "action": "Compass needle spinning wildly out of control; analog clock hands detaching and floating away into blue ocean haze.",
        "start_frame": "Navigational compass needle spinning erratically",
        "end_frame": "Clock face numbers floating away and dissolving into mist",
        "camera": "Macro shot looking down at tumbling compass and clock",
        "transition_in": "hard_cut",
        "transition_out": "cross_dissolve",
        "continuity_prev": "SHOT_44 spatial crash",
        "continuity_next": "SHOT_46 sunset humility",
        "graphic": "SPATIO-TEMPORAL COLLAPSE // COMPLETE COGNITIVE DISORIENTATION",
        "sfx": "Clock glass shatter + Echoing ticking fade"
    },
    # SHOT_46
    {
        "action": "Poetic wide shot: Golden hour sunlight breaking through clouds over calm ocean, human lifebuoy glowing small and humble.",
        "start_frame": "Wide golden sunlight streaming through ocean mist",
        "end_frame": "Tiny solitary lifebuoy centered in peaceful glowing waters",
        "camera": "Slow cinematic drone rise moving into golden sunset",
        "transition_in": "smooth_dissolve",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_45 disorientation",
        "continuity_next": "SHOT_47 complete evolutionary trade-off",
        "graphic": "THE 72-HOUR LESSON: HUMILITY BEFORE NATURE",
        "sfx": "Warm reflective synth pad + Gentle wave wash"
    },
    # SHOT_47: FULLY REFINED 3-STAGE EVOLUTIONARY TRADE-OFF
    {
        "action": "3-Stage Evolutionary diagram: (1) Aquatic Ancestor [Fins, Waterproof skin, Cold adaptation] -> (2) Terrestrial Hominid [Bipedal legs, Terrestrial skin, Reduced cold resistance] -> (3) Modern Human [High-calorie Brain: 20% metabolic cost].",
        "start_frame": "Ancient aquatic ancestor with fins and thick dermal armor",
        "end_frame": "Modern bipedal human silhouette with glowing 20% metabolic brain",
        "camera": "Smooth horizontal progression track across 3 evolutionary stages",
        "transition_in": "match_cut",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_46 nature humility",
        "continuity_next": "SHOT_48 blender metaphor",
        "graphic": "EVOLUTIONARY TRADE-OFF: FINS & COLD-DEFENSE FOR TERRESTRIAL BIPEDALISM & BRAIN",
        "sfx": "Evolution branch click + Energy pulse chime"
    },
    # SHOT_48
    {
        "action": "Metaphorical side-by-side: Giant modern cruise ship with technology vs tiny blade of dry grass facing giant ocean whirlpool vortex.",
        "start_frame": "Massive steel ocean liner cutting through storm",
        "end_frame": "Vulnerability contrast: Naked human like a dry blade of grass in vortex",
        "camera": "Split-screen scale comparison with dynamic vortex pull",
        "transition_in": "hard_cut",
        "transition_out": "whip_pan",
        "continuity_prev": "SHOT_47 evolutionary limits",
        "continuity_next": "SHOT_49 comic hiking comparison",
        "graphic": "NAKED PRIMATE vs OCEANO-SPHERIC POWER",
        "sfx": "Powerful ocean vortex roar"
    },
    # SHOT_49
    {
        "action": "Humorous 2D split comic: Two friends camping happily on mountain summit vs exhausted friends drinking coffee over glowing laptops.",
        "start_frame": "Comic panel 1: Mountain hiking high-five",
        "end_frame": "Comic panel 2: Late-night coding deadline with coffee mugs",
        "camera": "Static 2D comic strip animation with pop-in elements",
        "transition_in": "comic_pop",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_48 primal danger",
        "continuity_next": "SHOT_50 wave crash warning",
        "graphic": "SAFE WAYS TO TEST FRIENDSHIP: HIKING / WORK DEADLINES",
        "sfx": "Upbeat acoustic guitar strum + Coffee sip pop"
    },
    # SHOT_50
    {
        "action": "Massive dark blue tidal swell crashes dramatically across screen, wiping the frame clean with foaming white water.",
        "start_frame": "Enormous tidal wall towering over camera",
        "end_frame": "Wave crest collapsing into white foam wiping the screen",
        "camera": "Low-angle dramatic shot tilting up at impending wave collapse",
        "transition_in": "hard_cut",
        "transition_out": "wipe_by_wave",
        "continuity_prev": "SHOT_49 comic friendship",
        "continuity_next": "SHOT_51 interactive poll card",
        "graphic": "\"THE OCEAN NEVER JOKES.\"",
        "sfx": "Heavy crashing wave impact + Foam splash"
    },
    # SHOT_51
    {
        "action": "Interactive poll UI card overlays on screen with selectable timer buttons: [12 Hours] [24 Hours] [48 Hours] [Instant Surrender].",
        "start_frame": "Wave foam clears revealing clean interactive poll card",
        "end_frame": "Animated cursor hovering between '12 Hours' and 'Instant Surrender'",
        "camera": "Static motion graphic interactive card layout",
        "transition_in": "slide_up",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_50 wave wipe",
        "continuity_next": "SHOT_52 drinking ocean meme",
        "graphic": "COMMUNITY POLL: HOW MANY HOURS WOULD YOUR FRIEND LAST?",
        "sfx": "Interactive game show chime + Button hover click"
    },
    # SHOT_52
    {
        "action": "Funny cartoon meme: Friend trying to drink the whole ocean through an oversized straw with swollen comical cheeks.",
        "start_frame": "Cartoon friend holding giant red straw in ocean",
        "end_frame": "Puffed red cheeks straining to slurp entire sea",
        "camera": "Static 2D cartoon animation with bounce effect",
        "transition_in": "pop_in",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_51 poll card",
        "continuity_next": "SHOT_53 comment callout",
        "graphic": "MEME OPTION: DRINKING THE ENTIRE OCEAN OUT OF SPITE",
        "sfx": "Comedic straw slurping sound + Squeak"
    },
    # SHOT_53
    {
        "action": "Comment callout box slides in with animated cursor typing '@BestFriend' and glowing bouncing arrows pointing down to comments.",
        "start_frame": "Comment UI box sliding from bottom right",
        "end_frame": "Highlighted '@BestFriend' tag glowing with animated bouncing arrows",
        "camera": "Static UI overlay over dimmed ocean backdrop",
        "transition_in": "slide_in_right",
        "transition_out": "hard_cut",
        "continuity_prev": "SHOT_52 meme option",
        "continuity_next": "SHOT_54 end-screen CTA",
        "graphic": "TAG YOUR BEST FRIEND IN THE COMMENTS BELOW!",
        "sfx": "Keyboard typing clatter + Notification ding"
    },
    # SHOT_54
    {
        "action": "Full end-screen layout: Animated glowing Like thumb-up, Subscribe bell ringing with ripples, and Next Sci-Scenario video thumbnail card.",
        "start_frame": "Like and Subscribe icons animating with pulse rings",
        "end_frame": "Next video teaser thumbnail locked with subscribe button centered",
        "camera": "Static polished YouTube/Facebook end-screen card layout",
        "transition_in": "fade_in",
        "transition_out": "fade_to_black",
        "continuity_prev": "SHOT_53 comment callout",
        "continuity_next": "End of Video",
        "graphic": "LIKE & SUBSCRIBE // NEW SCI-SCENARIOS EVERY WEEK",
        "sfx": "Bell chime + Upbeat outro theme fanfare"
    }
]

# Generate detailed Markdown document
md = []
md.append("# Stage 4: Shot Breakdown & Visual Beat Plan (Production-Ready v2)")
md.append(f"**Project**: Ocean friend VI (`ocean_friend_vi`)\n")
md.append(f"**Total Audio Duration**: {data['total_duration']:.2f}s | **Total Shots**: {len(shots)} shots | **Avg Shot Duration**: {data['total_duration']/len(shots):.2f}s\n")
md.append("> [!IMPORTANT]")
md.append("> **Pipeline Architecture**: Every shot strictly aligns 1-to-1 with the actual transcribed voice sentence. Includes fact-checked scientific HUDs, Camera Motion, In/Out Transitions, and Frame-to-Frame Continuity for AI video generation and video editing.\n")
md.append("| Shot | Timecode | Voice Narration (Source of Truth) | Visual Action & Framing | Camera Motion | In / Out Transition | Continuity Flow | Fact-Checked HUD / Text | SFX Cue |")
md.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")

rich_json_output = []

for shot, enh in zip(shots, ENHANCED_SHOTS):
    sid = shot["shot_id"]
    st = shot["start"]
    en = shot["end"]
    dur = shot["duration"]
    txt = shot["text"]
    
    act = enh["action"]
    cam = enh["camera"]
    trans = f"`{enh['transition_in']}` → `{enh['transition_out']}`"
    cont = f"`{enh['continuity_prev']}` → `{enh['continuity_next']}`"
    grp = enh["graphic"]
    sfx = enh["sfx"]
    
    row = f"| **{sid}** | `{st:06.2f}–{en:06.2f}` ({dur:.2f}s) | \"{txt}\" | {act} | {cam} | {trans} | {cont} | `{grp}` | {sfx} |"
    md.append(row)
    
    rich_json_output.append({
        "shot_id": sid,
        "start": st,
        "end": en,
        "duration": dur,
        "voice_text": txt,
        "visual_action": act,
        "start_frame": enh["start_frame"],
        "end_frame": enh["end_frame"],
        "camera_motion": cam,
        "transition_in": enh["transition_in"],
        "transition_out": enh["transition_out"],
        "continuity_prev": enh["continuity_prev"],
        "continuity_next": enh["continuity_next"],
        "hud_graphic": grp,
        "sfx_cue": sfx
    })

OUTPUT_MD.write_text("\n".join(md), encoding="utf-8")
OUTPUT_JSON.write_text(json.dumps({"total_duration": data["total_duration"], "shots": rich_json_output}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"[+] Successfully generated production-ready {OUTPUT_MD} and {OUTPUT_JSON}!")

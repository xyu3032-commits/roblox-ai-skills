---
name: roblox-vehicle-handling
description: Tunes and implements physics-driven, constraint-based vehicles in Luau using numerical spring dynamics, Ackermann steering, friction curves, and explicit network ownership.
---

## When to Use

Use this skill when building wheeled ground vehicles that rely on Roblox's constraint physics engine rather than purely arcade raycast or kinematic CFrame architectures.

### Ideal Scenarios
- **Physics-simulated wheeled chassis**: Passenger cars, utility trucks, commercial trailers, and heavy off-road vehicles requiring natural mass response, body roll, suspension travel, and collision with uneven terrain.
- **Tuning physical handling characteristics**: Shifting handling dynamically between high-traction circuit grip, progressive understeer, and sustained drift behaviors.
- **Migrating away from legacy BodyMovers**: Upgrading old chassis that rely on deprecated instances (`BodyVelocity`, `BodyAngularVelocity`, `BodyBox`, `BodyThrust`) to modern mechanical constraints (`HingeConstraint`, `PrismaticConstraint`, `SpringConstraint`, `VectorForce`).
- **Deterministic suspension engineering**: Replacing guesswork values with calculated spring rates, damping coefficients, and Ackermann geometry.

### When NOT to Use
- **Pure Arcade/Micro-Machines Handling**: If your vehicle must stop instantly, rotate on an exact geometric pivot without mass inertia, or ignore terrain slopes, use a kinematic CFrame controller or a simple raycast/linear velocity setup.
- **Hovercraft or Tracked/Continuous-Tread Tanks**: Constraint-based wheel assemblies generate complex friction contacts along a track. Use specialized multi-raycast or direct impuse force modeling instead.
- **Massive Traffic/NPC Swarms (>100 active vehicles)**: Constraint assemblies impose non-negligible cost on the physics solver (`PGS Solver`). For ambient background traffic, use client-side visual interpolation or lightweight raycast physics.

---

## Core Principles

### 1. Constraint-Based Topology (The Mechanical Graph)
Modern Roblox vehicle physics relies entirely on the Projected Gauss-Seidel (PGS) physics solver. A rigid body assembly is composed of unanchored `BasePart` instances connected by `Constraint` objects.

```
VehicleModel (Model)
├── ChassisRoot (BasePart, PrimaryPart, Mass Hub)
│   ├── VehicleSeat
│   ├── VectorForce (Aerodynamic Downforce)
│   ├── FL_Spring (SpringConstraint) ──> FL_Knuckle
│   ├── FL_Prism (PrismaticConstraint) ──> FL_Knuckle
│   └── [Repeat for FR, RL, RR corners...]
├── FL_Knuckle (BasePart, Mass ~5-10)
│   └── FL_SteerHinge (HingeConstraint, Servo) ──> FL_Hub
├── FL_Hub (BasePart, Mass ~5-10)
│   └── FL_DriveHinge (HingeConstraint, Motor) ──> FL_Wheel
└── FL_Wheel (Cylinder/Ball BasePart)
```

- **ChassisRoot**: Houses 85–90% of the vehicle's total mass. Acts as the structural hub.
- **Knuckle & Hub**: Intermediate parts isolating degrees of freedom:
  - Knuckle handles **vertical travel** along the Z/Y plane via `PrismaticConstraint` + `SpringConstraint`.
  - Hub handles **steering yaw** via `HingeConstraint` configured as `ActuatorType.Servo`.
  - Wheel connects to the Hub via `HingeConstraint` configured as `ActuatorType.Motor` for propulsion, or `ActuatorType.None` for free-wheeling axles.

### 2. Assembly Hierarchy & The Anchored Part Rule
An assembly in Roblox is defined as a collection of `BasePart` instances joined together by rigid joints (`Weld`, `WeldConstraint`, `ManualWeld`, `Snap`).
- **The Absolute Rule**: If **any** `BasePart` within an unanchored mechanical assembly is set to `Anchored = true`, the **entire assembly becomes completely stationary**, freezing constraint resolution.
- Never anchor parking brakes, wheel chocks, or chassis roots. Brake using `HingeConstraint.AngularVelocity = 0` with high `MotorMaxTorque`, or by dynamically zeroing wheel velocities via physics constraints.

### 3. Mass Distribution & Center of Mass (CoM)
A vehicle's Center of Mass governs load transfer during acceleration, braking, and cornering.
- **Default Behavior**: Roblox computes the CoM as the volume-weighted centroid of all parts in the assembly. This usually places the CoM too high, causing immediate rollover during basic turns.
- **Controlled CoM Architecture**:
  1. Set decorative parts (body panels, glass, trim, seats) to `Massless = true`.
  2. Give the `ChassisRoot` explicit physical properties using `CustomPhysicalProperties.new(density, friction, elasticity, frictionWeight, elasticityWeight)`.
  3. Place a dedicated, invisible **Ballast Part** welded to the chassis. Set its density very high, and position it:
     - Vertically: At or below the wheel axle centerline (typically 0.2 to 0.5 studs above the bottom of the chassis).
     - Longitudinally: Biased 52–55% toward the front axle for stable understeer characteristics, or 48–50% for neutral/drift behavior.
  4. Inspect the resulting CoM in Studio via **Visualization Options -> Show Center of Mass**.

### 4. Suspension Physics by the Numbers
Do not guess spring values. Oscillating vehicles result from under-damped systems; rigid vehicles result from over-stiff springs.

Let:
- $m_w$ = Mass supported by a single wheel assembly in kilograms (stud units scale to kg: default density $1.0 \approx 1000 \text{ kg/m}^3$).
  $$m_w = \frac{\text{Total Vehicle Assembly Mass}}{4} \quad (\text{for a symmetrical 4-wheel car})$$
- $f_n$ = Desired natural frequency in Hertz (Hz):
  - Street / Sports Car: $1.8 \text{ Hz} - 2.5 \text{ Hz}$
  - Passenger Car: $1.2 \text{ Hz} - 1.6 \text{ Hz}$
  - Off-Road Truck: $0.8 \text{ Hz} - 1.2 \text{ Hz}$

#### Spring Stiffness ($k$):
$$\omega_n = 2 \pi f_n$$
$$k = m_w \cdot \omega_n^2 = m_w \cdot (2 \pi f_n)^2$$
Assign $k$ to `SpringConstraint.Stiffness`.

#### Damping Coefficient ($c$):
Critical damping is the threshold where the spring returns to rest without oscillating:
$$c_{\text{crit}} = 2 \sqrt{k \cdot m_w}$$
Apply a damping ratio $\zeta$ (zeta):
- Under-damped (typical car feel, absorbs bumps): $\zeta = 0.65 - 0.80$
- Critical (track car, minimal roll): $\zeta = 1.00$
$$c = \zeta \cdot c_{\text{crit}} = 2 \zeta \sqrt{k \cdot m_w}$$
Assign $c$ to `SpringConstraint.Damping`.

#### FreeLength & Limits:
- Set `PrismaticConstraint.LimitsEnabled = true`.
- Set `LowerLimit` to $-(\text{SuspensionTravel} / 2)$ and `UpperLimit` to $+(\text{SuspensionTravel} / 2)$.
- Set `SpringConstraint.FreeLength` to the distance between attachments when the suspension is at full extension (droop).

### 5. Steering Geometry: True Ackermann vs. Parallel
When a car navigates a turn, the inside wheel must turn at a sharper angle than the outside wheel because it follows a smaller radius curve.

```
       Inside Turn Radius < Outside Turn Radius
            [FL Wheel]          [FR Wheel]
                 \                  |
                  \                 |
                   \                |
                    \               |
                     ----------------
                            |
                        Rear Axle
```

If both wheels steer at the same angle (parallel steering), the inside tire scrubs sideways, inducing severe low-speed push/understeer and erratic high-speed stability.

Let:
- $L$ = Wheelbase length (distance between front and rear axles).
- $W$ = Track width (distance between left and right kingpins/knuckles).
- $\delta$ = Target turning angle of the virtual center wheel (steering command input).

The mathematically correct steering angles are:
$$\delta_{\text{inside}} = \arctan\left(\frac{L}{\frac{L}{\tan(\delta)} - \frac{W}{2}}\right)$$
$$\delta_{\text{outside}} = \arctan\left(\frac{L}{\frac{L}{\tan(\delta)} + \frac{W}{2}}\right)$$

Calculate these angles every frame on the client controlling the vehicle and write them to the `TargetAngle` of the left and right steering `HingeConstraint` servos.

### 6. Grip vs. Drift: Friction Calibration
Roblox calculates friction between two touching parts based on their combined `CustomPhysicalProperties`:
$$\mu_{\text{effective}} = \frac{\mu_1 \cdot w_1 + \mu_2 \cdot w_2}{w_1 + w_2}$$
To ensure vehicle tires dominate the friction equation regardless of road material:
- Set the tire `FrictionWeight` to a very high value ($100$ to $250$).
- Standard Road Surface: Set road parts to default physics properties (Friction $0.7$, Weight $1$).

#### Tire Friction Regimes:
- **Grip Setup**:
  - Tire `Friction = 1.5 - 2.0`
  - Tire `FrictionWeight = 100`
  - High lateral resistance prevents the rear axle from breaking loose under engine torque.
- **Drift Setup**:
  - Tire `Friction = 0.8 - 1.1`
  - Tire `FrictionWeight = 100`
  - Lower lateral friction threshold allows the rear wheels to slip sideways when lateral acceleration exceeds tire grip ($a_{\text{lat}} > \mu \cdot g$).

#### Aerodynamic Downforce:
Tires in Roblox do not have a load-sensitive friction coefficient (Pacejka model). To simulate real downforce and prevent high-speed lift or excessive oversteer:
- Place a `VectorForce` at the vehicle CoM.
- Direction: Points straight down along `-ChassisRoot.CFrame.UpVector`.
- Magnitude:
  $$F_{\text{down}} = \frac{1}{2} \cdot \rho_{\text{air}} \cdot C_L \cdot A \cdot v^2$$
  In practical Luau terms:
  $$F_{\text{down}} = \text{DownforceCoefficient} \cdot (\text{AssemblyLinearVelocity.Magnitude})^2$$

### 7. Drive Propulsion: Angular Velocity vs. Dynamic Torque
Using `HingeConstraint` in `ActuatorType.Motor` mode:
- **Vehicle Target Speed ($V$) to Wheel Angular Velocity ($\omega$)**:
  $$\omega = \frac{V}{R_{\text{wheel}}}$$
  Where $V$ is in studs/second, $R_{\text{wheel}}$ is wheel radius in studs, and $\omega$ is in radians/second.
- **Torque Budgeting**:
  Setting `MotorMaxTorque = math.huge` creates an unrealistic, rigid drive system that flips the car instantly on acceleration.
  Instead, scale `MotorMaxTorque` based on gear ratio, throttle input, and engine curves:
  $$\tau_{\text{applied}} = \tau_{\text{peak}} \cdot \text{Throttle} \cdot \left(1 - \frac{\omega_{\text{current}}}{\omega_{\text{max}}}\right)$$

### 8. Network Ownership Lifecycle
Roblox is a client-server distributed physics system. Physics calculations for an assembly are computed exclusively by a single machine (the network owner) and replicated to all others.
- **Failure Mode**: If network ownership remains with the Server, input roundtrip latency (Ping $\times 2$) delays steering and throttle response, making vehicles undriveable.
- **Correct Flow**:
  1. Driver sits down in `VehicleSeat`.
  2. Server detects `VehicleSeat.Occupant ~= nil`.
  3. Server invokes `ChassisRoot:SetNetworkOwner(driverPlayer)`.
  4. Driver's client detects ownership and runs high-frequency local steering, drive motors, and downforce calculations in `RunService.PreSimulation`.
  5. Driver leaves seat.
  6. Server immediately calls `ChassisRoot:SetNetworkOwner(nil)` to return physics authority to the server.

---

## Workflow

```
[1. Assembly Topology] ──> [2. Suspension Linkage] ──> [3. Steering Linkage]
           │
           v
[4. Propulsion Drive] ──> [5. CoM & Ballast]      ──> [6. Tire Friction]
           │
           v
[7. Network Ownership] ──> [8. Client Drive Loop]  ──> [9. Quantitative Dial-in]
```

### Step 1: Model Topology and Collision Groups
1. Create a `CollisionGroup` named `VehicleInternal`.
2. Configure `CollisionGroup`: set `VehicleInternal` to **not** collide with `VehicleInternal`.
3. Assign all hubs, knuckles, chassis structural braces, and wheels to `VehicleInternal`. This prevents the wheels from snagging on the wheel wells or suspension knuckles while preserving full collision against terrain and the environment.

### Step 2: Establish the Suspension Kinematics
1. For each wheel corner (e.g., `FL`), create two attachments on `ChassisRoot`:
   - `FL_ChassisAttachment`
   - Set orientation so its SecondaryAxis aligns with the desired travel vector (usually straight up `(0, 1, 0)`).
2. Create an attachment on `FL_Knuckle`: `FL_KnuckleAttachment`.
3. Create a `PrismaticConstraint`:
   - `Attachment0 = FL_ChassisAttachment`
   - `Attachment1 = FL_KnuckleAttachment`
   - Enable `LimitsEnabled = true`. Set bounds (e.g., `LowerLimit = -0.6`, `UpperLimit = 0.6`).
4. Create a `SpringConstraint`:
   - Connect between `FL_ChassisAttachment` and `FL_KnuckleAttachment`.
   - Compute and set `Stiffness` and `Damping` using the formulas from [Core Principles: Section 4](#4-suspension-physics-by-the-numbers).

### Step 3: Configure Steering Hinges
1. Place `FL_SteerAttachment` on `FL_Knuckle` and `FL_HubAttachment` on `FL_Hub`.
2. Ensure both attachments have their `Axis` pointing along the vertical yaw vector `(0, 1, 0)`.
3. Create a `HingeConstraint`:
   - Connect `FL_SteerAttachment` to `FL_HubAttachment`.
   - Set `ActuatorType = Enum.ActuatorType.Servo`.
   - Set `ServoMaxTorque` sufficiently high to overcome tire lateral friction (e.g., $10{,}000$ to $50{,}000 \text{ stud}\cdot\text{mass units}$).
   - Set `AngularSpeed` to realistic steering wheel speeds (e.g., $3.0 - 5.0 \text{ rad/s}$).

### Step 4: Configure Drive Axles
1. Place wheel attachments at the center of `FL_Hub` and `FL_Wheel`.
2. Ensure both attachment axes point horizontally along the wheel's rotation axis.
3. Create a `HingeConstraint`:
   - Set `ActuatorType = Enum.ActuatorType.Motor`.
   - Front-Wheel Drive (FWD): Motorize front wheels; rear wheels set to `ActuatorType.None`.
   - Rear-Wheel Drive (RWD): Motorize rear wheels; front wheels set to `ActuatorType.None`.
   - All-Wheel Drive (AWD): Motorize all four wheels, splitting torque $50/50$ or $40/60$ front-to-rear.

### Step 5: Ballast & Center of Mass Calibration
1. Calculate vehicle dry assembly mass.
2. Insert a dedicated ballast part:
   - Size: Flat plate, e.g., `Vector3.new(4, 0.5, 8)`.
   - Position: Slung beneath the floorboards, centered between axles.
   - Weld to `ChassisRoot` using a `WeldConstraint`.
   - Set `CustomPhysicalProperties`: Adjust density so the ballast accounts for $60\% - 75\%$ of the total vehicle mass.
3. Verify that the Center of Mass sits directly beneath or at axle height.

### Step 6: Tire Contact Surface Properties
1. Select all 4 wheel parts.
2. Enable `CustomPhysicalProperties = true`.
3. Assign values based on target handling profile:
   ```
   Grip Profile:
     Density: 1.0
     Friction: 1.6
     Elasticity: 0.05
     FrictionWeight: 100
     ElasticityWeight: 1
   ```
4. Verify wheel collision mesh: Use spherical collision (`CollisionFidelity.PreciseConvexDecomposition` or a invisible spherical/cylindrical collision mesh) to avoid polygon edge snagging.

### Step 7: Wire Network Ownership on the Server
1. Monitor `VehicleSeat.ChildAdded` or `:GetPropertyChangedSignal("Occupant")`.
2. If `Occupant` is valid:
   - Resolve the `Player` character from the `Humanoid`.
   - Call `ChassisRoot:SetNetworkOwner(player)`.
3. If `Occupant == nil`:
   - Call `ChassisRoot:SetNetworkOwner(nil)` (returns authority to server).
   - Engage emergency brakes (`HingeConstraint.AngularVelocity = 0`, high holding torque).

### Step 8: Build the Dynamic Client Control Loop
1. Run exclusively in `RunService.PreSimulation` (prior to solver execution).
2. Read `VehicleSeat.ThrottleFloat` and `VehicleSeat.SteerFloat`.
3. Apply:
   - Speed-sensitive steering attenuation (reduce max turn angle at high speeds).
   - Ackermann angle split (separate inside/outside targets).
   - Downforce application based on current forward velocity.
   - Motor angular velocity and torque limits based on an engine curve.

### Step 9: Quantitative Dial-in & Telemetry
1. Log suspension displacement, lateral G-force, and slip metrics to Studio Output.
2. Execute the verification tests listed in [Verification](#verification).
3. Tune numerically using the [Tuning Checklist](#tuning-checklist).

---

## Luau Patterns

### Pattern 1: Authoritative Network Ownership & Seat Manager (Server)
This server script manages physics handoff, network ownership, and prevents unowned physics drift or seat-ejection exploits.

```lua
--!strict
local Players = game:GetService("Players")

local chassisModel = script.Parent :: Model
local chassisRoot = chassisModel:WaitForChild("ChassisRoot") :: BasePart
local vehicleSeat = chassisModel:WaitForChild("VehicleSeat") :: VehicleSeat

-- Cache wheel drive hinges for emergency braking
local driveHinges: { HingeConstraint } = {}
for _, descendant in chassisModel:GetDescendants() do
	if descendant:IsA("HingeConstraint") and descendant.Name:match("DriveHinge$") then
		table.insert(driveHinges, descendant)
	end
end

local function applyParkingBrake(engaged: boolean)
	for _, hinge in driveHinges do
		if engaged then
			hinge.ActuatorType = Enum.ActuatorType.Motor
			hinge.AngularVelocity = 0
			hinge.MotorMaxTorque = 50000
		else
			hinge.MotorMaxTorque = 0
		end
	end
end

local function onOccupantChanged()
	local humanoid = vehicleSeat.Occupant
	if humanoid then
		local character = humanoid.Parent
		local player = Players:GetPlayerFromCharacter(character)

		if player then
			-- Assign network ownership to the pilot
			local success, err = pcall(function()
				chassisRoot:SetNetworkOwner(player)
			end)

			if not success then
				warn("[VehicleServer] Failed to assign network owner:", err)
			else
				-- Release brake when driver takes control
				applyParkingBrake(false)
			end
		end
	else
		-- Return ownership to server to prevent physics glitching/abandonment
		local success, err = pcall(function()
			chassisRoot:SetNetworkOwner(nil)
		end)

		if not success then
			warn("[VehicleServer] Failed to reset network owner:", err)
		end

		-- Lock wheels on exit
		applyParkingBrake(true)
	end
end

vehicleSeat:GetPropertyChangedSignal("Occupant"):Connect(onOccupantChanged)

-- Handle case where occupant is already seated on startup
if vehicleSeat.Occupant then
	onOccupantChanged()
else
	applyParkingBrake(true)
end
```

### Pattern 2: Client Driver Controller (Ackermann Steering, Speed Falloff, Downforce)
This client script executes on the driver's machine during `RunService.PreSimulation`, reading raw seat inputs and updating constraints with calculated physical properties.

```lua
--!strict
local RunService = game:GetService("RunService")

local vehicleModel = script.Parent :: Model
local chassisRoot = vehicleModel:WaitForChild("ChassisRoot") :: BasePart
local vehicleSeat = vehicleModel:WaitForChild("VehicleSeat") :: VehicleSeat

-- Attachment points for downforce
local downforceAttachment = chassisRoot:WaitForChild("CenterAttachment") :: Attachment
local downforceVectorForce = chassisRoot:WaitForChild("DownforceForce") :: VectorForce

-- Steering Servos
local steerLeftHinge = vehicleModel:WaitForChild("FL_Hub"):WaitForChild("FL_SteerHinge") :: HingeConstraint
local steerRightHinge = vehicleModel:WaitForChild("FR_Hub"):WaitForChild("FR_SteerHinge") :: HingeConstraint

-- Drive Motors
local motorLeft = vehicleModel:WaitForChild("RL_Hub"):WaitForChild("RL_DriveHinge") :: HingeConstraint
local motorRight = vehicleModel:WaitForChild("RR_Hub"):WaitForChild("RR_DriveHinge") :: HingeConstraint

-- Vehicle Dimensions & Geometric Constants (in studs)
local WHEELBASE = 11.5 -- Distance from front axle to rear axle
local TRACK_WIDTH = 6.2 -- Distance between left and right steer pins
local WHEEL_RADIUS = 1.6 -- Radius of drive tires

-- Tuning Specifications
local MAX_STEER_ANGLE_RAD = math.rad(32) -- Peak steering lock at zero speed
local MIN_STEER_ANGLE_RAD = math.rad(11) -- High-speed steering lock
local SPEED_FALLOFF_THRESHOLD = 90 -- Studs/sec where steer angle reaches minimum
local TOP_SPEED_STUDS_SEC = 140 -- Terminal velocity target
local MAX_DRIVE_TORQUE = 22000 -- Maximum propulsion torque (stud*mass units)
local DOWNFORCE_COEFF = 2.8 -- Aerodynamic downforce scalar

local function computeAckermann(targetAngle: number, wheelbase: number, trackWidth: number): (number, number)
	if math.abs(targetAngle) < 0.0001 then
		return 0, 0
	end

	local cotSteer = 1 / math.tan(targetAngle)
	local halfTrackOverBase = (trackWidth * 0.5) / wheelbase

	-- Ackermann kinematic formulas
	local leftAngle = math.atan(1 / (cotSteer - halfTrackOverBase))
	local rightAngle = math.atan(1 / (cotSteer + halfTrackOverBase))

	return leftAngle, rightAngle
end

local function onPreSimulation(_deltaTime: number)
	-- Verify local player is currently operating this vehicle
	if not vehicleSeat.Occupant then return end

	local currentVelocity = chassisRoot.AssemblyLinearVelocity
	local forwardSpeed = chassisRoot.CFrame.LookVector:Dot(currentVelocity)
	local absoluteSpeed = currentVelocity.Magnitude

	----------------------------------------------------------------------
	-- 1. Dynamic Speed-Sensitive Steering
	----------------------------------------------------------------------
	local steerRatio = math.clamp(1 - (absoluteSpeed / SPEED_FALLOFF_THRESHOLD), 0, 1)
	local activeMaxSteer = MIN_STEER_ANGLE_RAD + (MAX_STEER_ANGLE_RAD - MIN_STEER_ANGLE_RAD) * steerRatio

	local targetCenterAngle = -vehicleSeat.SteerFloat * activeMaxSteer
	local leftSteerTarget, rightSteerTarget = computeAckermann(targetCenterAngle, WHEELBASE, TRACK_WIDTH)

	steerLeftHinge.TargetAngle = math.deg(leftSteerTarget)
	steerRightHinge.TargetAngle = math.deg(rightSteerTarget)

	----------------------------------------------------------------------
	-- 2. Dynamic Propulsion & Braking
	----------------------------------------------------------------------
	local throttle = vehicleSeat.ThrottleFloat
	local maxWheelAngularVelocity = (TOP_SPEED_STUDS_SEC / WHEEL_RADIUS)

	if math.abs(throttle) > 0.05 then
		-- Engine Torque Falloff: Torque decreases as wheel reaches top angular velocity
		local currentWheelAngVel = math.abs(motorLeft.CurrentAngle) -- Approximate or measure
		local torqueFactor = math.clamp(1 - (forwardSpeed / TOP_SPEED_STUDS_SEC), 0.15, 1.0)
		local appliedTorque = MAX_DRIVE_TORQUE * torqueFactor

		motorLeft.MotorMaxTorque = appliedTorque
		motorRight.MotorMaxTorque = appliedTorque

		motorLeft.AngularVelocity = throttle * maxWheelAngularVelocity
		motorRight.AngularVelocity = throttle * maxWheelAngularVelocity
	else
		-- Engine braking / Coast damping
		motorLeft.MotorMaxTorque = 1200
		motorRight.MotorMaxTorque = 1200
		motorLeft.AngularVelocity = 0
		motorRight.AngularVelocity = 0
	end

	----------------------------------------------------------------------
	-- 3. Dynamic Aerodynamic Downforce
	----------------------------------------------------------------------
	-- Force scales with velocity squared (v^2)
	local downforceMagnitude = DOWNFORCE_COEFF * (forwardSpeed * forwardSpeed)
	downforceVectorForce.Force = Vector3.new(0, -downforceMagnitude, 0)
end

-- Bind directly to physics step pipeline
RunService.PreSimulation:Connect(onPreSimulation)
```

### Pattern 3: Automatic Suspension Spring Calculator Module
Use this utility module during vehicle setup or init scripts to automatically compute mathematically correct spring stiffness and damping from vehicle mass.

```lua
--!strict
local SuspensionMath = {}

export type SpringParameters = {
	stiffness: number,
	damping: number,
	freeLength: number,
}

--[=[
    Calculates physically accurate SpringConstraint parameters for a balanced suspension.
    @param totalAssemblyMass Total mass of the vehicle assembly (studs/mass).
    @param wheelCount Number of supporting suspension corners (typically 4).
    @param naturalFrequency Natural oscillation frequency in Hz (Default: 1.8 for street).
    @param dampingRatio Viscous damping ratio (0.7 = optimal critically damped feel).
    @param suspensionStroke Total vertical distance the wheel can travel in studs.
]=]
function SuspensionMath.calculateSpringConstants(
	totalAssemblyMass: number,
	wheelCount: number,
	naturalFrequency: number?,
	dampingRatio: number?,
	suspensionStroke: number?
): SpringParameters
	local fn = naturalFrequency or 1.8
	local zeta = dampingRatio or 0.72
	local stroke = suspensionStroke or 1.2

	-- Mass distribution per individual corner
	local cornerMass = totalAssemblyMass / wheelCount

	-- Angular natural frequency: omega_n = 2 * pi * f_n
	local omegaN = 2 * math.pi * fn

	-- Spring stiffness: k = m * omega_n^2
	local stiffness = cornerMass * (omegaN * omegaN)

	-- Critical damping: c_crit = 2 * sqrt(k * m)
	local criticalDamping = 2 * math.sqrt(stiffness * cornerMass)

	-- Actual viscous damping: c = zeta * c_crit
	local damping = zeta * criticalDamping

	return {
		stiffness = stiffness,
		damping = damping,
		freeLength = stroke * 1.25, -- 25% droop extension margin
	}
end

return SuspensionMath
```

---

## Platform Pitfalls

### 1. Anchored Assemblies Breaking Constraints
- **The Pitfall**: Inserting a pre-built light kit, custom bumper, or seat that contains even one `Anchored = true` part into the vehicle model.
- **The Result**: The physics engine immediately merges the entire vehicle assembly into the world frame. The vehicle will not move, suspension will not flex, and no warnings are emitted in the console.
- **The Fix**: Run this safeguard in your vehicle initialization script:
  ```lua
  for _, part in vehicleModel:GetDescendants() do
      if part:IsA("BasePart") and part.Anchored then
          warn("[VehicleCheck] Anchored part detected and unlocked:", part:GetFullName())
          part.Anchored = false
      end
  end
  ```

### 2. Network Ownership Ping-Pong
- **The Pitfall**: Leaving network ownership set to `Auto` (`chassisRoot:SetNetworkOwner(nil)` before a player sits down, or relying on Roblox's automatic proximity-based ownership transfer).
- **The Result**: As the vehicle drives between players or moves quickly, the server flips ownership back and forth between the driver and the server. The vehicle hitches, teleports backwards, springs violently pop, and controls lock up for hundreds of milliseconds.
- **The Fix**: Strictly assign network ownership using `BasePart:SetNetworkOwner(player)` exclusively when an occupant enters the seat, and revoke it explicitly when they leave.

### 3. Solver Explosions via Wheel Attachment Misalignment
- **The Pitfall**: Aligning the `PrismaticConstraint` axis even slightly out of plane with the `HingeConstraint` drive axis.
- **The Result**: When the suspension compresses, the hinge attempts to rotate along an axis fighting the prismatic slider. The PGS solver attempts to resolve conflicting infinite constraints, producing massive velocities that fling the vehicle into the void (`NaN` position coordinates).
- **The Fix**: Ensure knuckle attachments share exact identical world-space directional orientations using Attachment CFrame alignment tools in Studio.

### 4. Polygon Catching on Procedural/Smooth Terrain
- **The Pitfall**: Using blocky parts or raw `BlockMesh` instances for wheel parts.
- **The Result**: When driving over Roblox smooth terrain or part seams, the microscopic sharp vertices of the wheel hit the polygon boundaries of the terrain voxels, causing the vehicle to suddenly vault into the air at high speeds.
- **The Fix**: 
  - Ensure all wheels are instances of `Part` with `Shape = Enum.PartType.Cylinder` or use invisible, non-rendered spherical collider parts (`Shape = Enum.PartType.Ball`) welded to the hubs with actual visual wheel meshes set to `CanCollide = false`.

### 5. Excessive Damping Inducing Physics Freezes
- **The Pitfall**: Setting `SpringConstraint.Damping` arbitrarily high (e.g., $100{,}000$) to eliminate bounce.
- **The Result**: An over-damped system causes the PGS solver to lock up spring compression. If the car impacts a curb, the force cannot be absorbed, translating the shock directly to the chassis assembly and flipping the vehicle instantly.
- **The Fix**: Adhere strictly to the critical damping equation: $c \le 2 \cdot \sqrt{k \cdot m_w}$. Never exceed $\zeta = 1.2$.

---

## Verification

Execute these systematic steps in Studio and live servers to confirm vehicle stability and handling fidelity:

### 1. Verification of Network Ownership
- **Action**: Start a Local Server test with 2 Players in Studio.
- **Visual Aid**: In Studio, go to **Physics -> Settings -> Show Network Owners**.
- **Pass Criteria**:
  - The empty vehicle must display a light-gray aura (Server ownership).
  - When Player 1 enters the `VehicleSeat`, the vehicle's bounding box and all assembly components must instantly turn to Player 1's debug color (e.g., Bright Red or Bright Green).
  - When Player 1 exits, the vehicle must immediately return to light gray.
  - No client-side stuttering or micro-teleports should occur during cornering.

### 2. Step Response / Suspension Drop Test
- **Action**: Position the vehicle $4 \text{ studs}$ in the air above flat terrain using Studio tools. Begin the simulation.
- **Measurement**: Watch the suspension compress and rebound upon hitting the ground:
  - **Pass Criteria**: The vehicle should hit the ground, compress once to approximately $60\% - 75\%$ of maximum suspension stroke, bounce back up once without tires leaving the ground, and settle into rest within $1.0 - 1.2 \text{ seconds}$.
  - **Fail (Under-damped)**: The car bounces multiple times like a pogo stick ($\zeta < 0.5$). Increase `SpringConstraint.Damping`.
  - **Fail (Over-damped/Too Stiff)**: The chassis does not visibly compress, or bounces completely off the ground upon contact ($\zeta > 1.2$). Decrease `SpringConstraint.Stiffness`.

### 3. Center of Mass Verification Script
Run this snippet in the Studio Command Bar to print the vehicle assembly's mass, center of mass position, and verify no parts are anchored:

```lua
local vehicle = workspace:FindFirstChild("VehicleModel") :: Model
assert(vehicle, "VehicleModel not found")

local chassisRoot = vehicle:FindFirstChild("ChassisRoot") :: BasePart
assert(chassisRoot, "ChassisRoot missing")

local totalMass = 0
local anchoredCount = 0

for _, part in vehicle:GetDescendants() do
	if part:IsA("BasePart") then
		if part.Anchored then
			anchoredCount += 1
			warn("Anchored part found:", part:GetFullName())
		end
		totalMass += part.AssemblyMass
	end
end

print(string.format("=== VEHICLE ASSEMBLY REPORT ==="))
print(string.format("Total Assembly Mass: %.2f", chassisRoot.AssemblyMass))
print(string.format("Anchored Parts Count: %d (MUST BE 0)", anchoredCount))
print(string.format("Center of Mass Local Offset: %s", tostring(chassisRoot.AssemblyCenterOfMass - chassisRoot.Position)))
```

### 4. Turning Radius & Ackermann Verification
- **Action**: Drive the vehicle in a tight circle on flat terrain at low speed ($10 \text{ studs/s}$).
- **Pass Criteria**: Both front wheels track along smooth, concentric circles without skipping or jittering. The inside wheel should visibly show a sharper steering angle than the outside wheel.

---

## Tuning Checklist

| Property | Default Starting Value | Sport / Track | Off-Road Truck | Drift Machine |
| :--- | :--- | :--- | :--- | :--- |
| **Natural Frequency ($f_n$)** | $1.5 \text{ Hz}$ | $2.2 \text{ Hz}$ | $1.0 \text{ Hz}$ | $1.8 \text{ Hz}$ |
| **Damping Ratio ($\zeta$)** | $0.70$ | $0.85$ | $0.60$ | $0.75$ |
| **Suspension Stroke** | $1.0 \text{ studs}$ | $0.6 \text{ studs}$ | $2.2 \text{ studs}$ | $0.8 \text{ studs}$ |
| **Tire Friction ($\mu$)** | $1.5$ | $1.9$ | $1.4$ | $0.95$ |
| **Tire Friction Weight** | $100$ | $150$ | $100$ | $100$ |
| **CoM Height (Above Axle)**| $0.0 \text{ studs}$ | $-0.5 \text{ studs}$ | $+0.4 \text{ studs}$ | $-0.2 \text{ studs}$ |
| **CoM Bias (Front/Rear)** | $50 / 50$ | $53 / 47$ | $48 / 52$ | $46 / 54$ |
| **Max Steer Angle (Lock)** | $30^\circ$ | $26^\circ$ | $35^\circ$ | $42^\circ$ |
| **Steer Angle at Top Speed**| $12^\circ$ | $8^\circ$ | $14^\circ$ | $18^\circ$ |
| **Downforce Coefficient** | $1.5$ | $3.5$ | $0.0$ | $0.8$ |

### Diagnostic Decision Flowchart
When unexpected handling artifacts occur during testing, consult this table:

```
SYMPTOM: Car flips over immediately upon cornering
├─► Check: Is Center of Mass higher than axle height?
│   └─► YES: Increase Ballast part density; move ballast position down below axle line.
└─► Check: Is Tire Friction excessively high (> 2.5)?
    └─► YES: Lower tire friction to ~1.4 - 1.6; ensure Tire FrictionWeight = 100.

SYMPTOM: Front wheels slide, car refuses to turn at speed (Severe Understeer)
├─► Check: Steering angle too high for speed, inducing lateral scrub?
│   └─► YES: Reduce MIN_STEER_ANGLE_RAD in high-speed falloff calculations.
├─► Check: Is front downforce insufficient?
│   └─► YES: Shift VectorForce attachment position forward toward front axle.
└─► Check: CoM too far forward?
    └─► YES: Shift ballast part slightly toward center/rear.

SYMPTOM: Car spins out violently when initiating a slight turn (Snap Oversteer)
├─► Check: Rear suspension bottoming out?
│   └─► YES: Increase rear spring stiffness ($k$) and lengthen lower prismatic limits.
├─► Check: Rear tires breaking traction before front tires?
│   └─► YES: Increase rear tire friction relative to front, or move CoM slightly forward.
└─► Check: Downforce absent at high speeds?
    └─► YES: Increase DOWNFORCE_COEFF on ChassisRoot.

SYMPTOM: Wheels shake, jitter, or oscillate rapidly when vehicle is parked
├─► Check: Damping value computed higher than critical threshold?
│   └─► YES: Lower damping to critical damping threshold: $c = 2 \cdot \zeta \cdot \sqrt{k \cdot m_w}$.
└─► Check: Mass of Knuckle/Hub parts too small?
    └─► YES: PGS solver struggles with huge mass ratios. Ensure Hub and Knuckle parts 
             have a mass of at least 2% to 5% of the total vehicle assembly mass.
```

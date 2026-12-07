from pygame import *
import factory as fac
from copy import copy
from math import dist

init()

window = display.set_mode(display.get_desktop_sizes()[0], NOFRAME)
display.set_caption("factory game")

winx, winy = window.get_size()

# must import after display initialisation due to pygames convert() requiring it
import pygameui

TILESIZE = 64

_transportFrameSync = 0

lastCameraPos = [0, 0]
cameraPos = [0, 0] # measured in world pos
renderDistance = 3

# sets are perfect for unique records of ids. i shouldve thought of this earlier
visibleTransports: set[int] = set()
visibleMachines: set[int] = set()
visibleProducers: set[int] = set()
visibleInventories: set[int] = set()
visibleRouters: set[int] = set()
visibleItems: dict[int, "Item"] = {}
visibleSprites: list[pygameui.Sprite] = []
# the seemingly complex keys ensure that every tranport and id sprite pairs are able to be referenced uniquely
componentSprites: dict[int, list[pygameui.Sprite]] = {}
visibleTransportSprites: dict[tuple[int, tuple[int, int]], pygameui.Sprite] = {}
occupiedSpaces: set[tuple[int, int]] = set()
visibleTransportsAt: dict[tuple[int, int], int] = {}
visibleComponentsAt: dict[tuple[int, int], int] = {}

#* producers
_BasicDrillFrames = [image.load(f"Images/Producer/Drill/Drill{i}.png").convert_alpha() for i in range(1, 7)]

#* machines
_BasicFurnaceFrames    = [image.load(f"Images/Machine/Furnace/Furnace{i}.png").convert_alpha() for i in range(1, 7)]
_AdvancedFurnaceFrames = [image.load(f"Images/Machine/Furnace/AdvancedFurnace{i}.png").convert_alpha() for i in range(1, 7)]

_BasicPressFrames = [image.load(f"Images/Machine/Press/Press{i}.png").convert_alpha() for i in range(1, 12)]

_BasicAssemblerFrames = [image.load(f"Images/Machine/Assembler/Assembler{i}.png").convert_alpha() for i in range(1, 33)]

_BasicExtruderFrames = [image.load(f"Images/Machine/Extruder/Extruder{i}.png").convert_alpha() for i in range(1, 6)]

_BasicCutterFrames    = [image.load(f"Images/Machine/Cutter/Cutter{i}.png").convert_alpha() for i in range(1, 31)]
_AdvancedCutterFrames = [image.load(f"Images/Machine/Cutter/AdvancedCutter{i}.png").convert_alpha() for i in range(1, 31)]
_SuperCutterFrames = [image.load(f"Images/Machine/Cutter/SuperCutter{i}.png").convert_alpha() for i in range(1, 53)]

#* inventories
_BasicContainerSprite = image.load("Images/Inventory/Container/BasicContainer.png").convert_alpha()

#* transports
_BasicConveyorStraightFrames    = [image.load(f"Images/Transport/Conveyorbelt/ConveyorStraight/ConveyorStraight{i}.png").convert_alpha() for i in range(1, 9)]
_BasicConveyorTurnFrames        = [image.load(f"Images/Transport/Conveyorbelt/ConveyorTurn/ConveyorTurn{i}.png").convert_alpha() for i in range(1, 9)]
_AdvancedConveyorStraightFrames = [image.load(f"Images/Transport/Conveyorbelt/ConveyorStraight/AdvancedConveyorStraight{i}.png").convert_alpha() for i in range(1, 9)]
_AdvancedConveyorTurnFrames     = [image.load(f"Images/Transport/Conveyorbelt/ConveyorTurn/AdvancedConveyorTurn{i}.png").convert_alpha() for i in range(1, 9)]
_SuperConveyorStraightFrames = [image.load(f"Images/Transport/Conveyorbelt/ConveyorStraight/SuperConveyorStraight{i}.png").convert_alpha() for i in range(1, 9)]
_SuperConveyorTurnFrames     = [image.load(f"Images/Transport/Conveyorbelt/ConveyorTurn/SuperConveyorTurn{i}.png").convert_alpha() for i in range(1, 9)]

#* routers
_FourWayDistributor = image.load(f"Images/Router/FourWayDistributor.png").convert_alpha()
_TwoWayDistributor  = image.load(f"Images/Router/TwoWayDistributor.png").convert_alpha()

#* items
_CoalSprite        = image.load("Images/Item/Ore/Coal.png").convert_alpha()
_DiamondSprite     = image.load("Images/Item/Ore/Diamond.png").convert_alpha()
_IronOreSprite     = image.load("Images/Item/Ore/IronOre.png").convert_alpha()
_CopperOreSprite   = image.load("Images/Item/Ore/CopperOre.png").convert_alpha()
_GoldOreSprite     = image.load("Images/Item/Ore/GoldOre.png").convert_alpha()
_TitaniumOreSprite = image.load("Images/Item/Ore/TitaniumOre.png").convert_alpha()
_UraniumOreSprite  = image.load("Images/Item/Ore/UraniumOre.png").convert_alpha()
_TungstenOreSprite = image.load("Images/Item/Ore/TungstenOre.png").convert_alpha()

_SteelIngotSprite    = image.load("Images/Item/Ingot/SteelIngot.png").convert_alpha()
_IronIngotSprite     = image.load("Images/Item/Ingot/IronIngot.png").convert_alpha()
_CopperIngotSprite   = image.load("Images/Item/Ingot/CopperIngot.png").convert_alpha()
_GoldIngotSprite     = image.load("Images/Item/Ingot/GoldIngot.png").convert_alpha()
_TitaniumIngotSprite = image.load("Images/Item/Ingot/TitaniumIngot.png").convert_alpha()
_TungstenIngotSprite = image.load("Images/Item/Ingot/TungstenIngot.png").convert_alpha()

_SteelPlateSprite      = image.load("Images/Item/Plate/SteelPlate.png").convert_alpha()
_IronPlateSprite       = image.load("Images/Item/Plate/IronPlate.png").convert_alpha()
_CopperPlateSprite     = image.load("Images/Item/Plate/CopperPlate.png").convert_alpha()
_TitaniumPlateSprite   = image.load("Images/Item/Plate/IronPlate.png").convert_alpha()
_ReinforcedPlateSprite = image.load("Images/Item/Plate/ReinforcedPlate.png").convert_alpha()
_TungstenPlateSprite   = image.load("Images/Item/Plate/TungstenPlate.png").convert_alpha()

_IronRodSprite     = image.load("Images/Item/Rod/IronRod.png").convert_alpha()
_SteelRodSprite    = image.load("Images/Item/Rod/SteelRod.png").convert_alpha()
_TitaniumRodSprite = image.load("Images/Item/Rod/TitaniumRod.png").convert_alpha()
_UraniumRodSprite  = image.load("Images/Item/Rod/UraniumRod.png").convert_alpha()

_CopperWireSprite = image.load("Images/Item/Wire/CopperWire.png").convert_alpha()
_GoldWireSprite   = image.load("Images/Item/Wire/GoldWire.png").convert_alpha()

_SteelFrameSprite = image.load("Images/Item/Frame/Frame.png").convert_alpha()

_IronGearSprite       = image.load("Images/Item/Gear/IronGear.png").convert_alpha()
_IronSpringSprite     = image.load("Images/Item/Spring/IronSpring.png").convert_alpha()
_IronScrewSprite      = image.load("Images/Item/Screw/IronScrew.png").convert_alpha()
_TitaniumGearSprite   = image.load("Images/Item/Gear/TitaniumGear.png").convert_alpha()
_TitaniumSpringSprite = image.load("Images/Item/Spring/TitaniumSpring.png").convert_alpha()

_SimpleMechanicPartsSprite   = image.load("Images/Item/MechanicParts/SimpleMechanicParts.png").convert_alpha()
_AdvancedMechanicPartsSprite = image.load("Images/Item/MechanicParts/AdvancedMechanicParts.png").convert_alpha()

_SimpleCircuitSprite   = image.load("Images/Item/Circuit/SimpleCircuit.png").convert_alpha()
_AdvancedCircuitSprite = image.load("Images/Item/Circuit/AdvancedCircuit.png").convert_alpha()

_CentralProcessingUnit = image.load("Images/Item/ComputerParts/CPU.png").convert_alpha()
_RadarSprite = image.load("Images/Item/ComputerParts/Radar.png").convert_alpha()

#* particles
_TwinkleParticle = image.load("Images/Particle/Twinkle.png").convert_alpha()

_EldarParticle = image.load("Images/eldar1.png").convert_alpha()
_JoshParticle = image.load("Images/josh1.png").convert_alpha()

class Producer(pygameui.AnimatableSprite):
    def __init__(self, x, y, id, worldPos, type, material = None, **kwargs):
        self.particles = []
                
        super().__init__(x, y, w = 2 * TILESIZE, h = 2 * TILESIZE, **kwargs)
        
        materialColor = {
            "Coal":       (10, 10, 10),
            "IronOre":    (240, 240, 240),
            "CopperOre":  (206, 146, 72), 
            "GoldOre":    (217, 189, 89),
            "UraniumOre": (73, 130, 82),
            None: None
        }[material]
        
        match type:
            case "BasicDrill":
                self._image = _BasicDrillFrames[0]
                self._OriginalImage = _BasicDrillFrames[0]
                
                self.addAnimation("drill", *_BasicDrillFrames)
                self.startAnimation("drill", 8)
                
                multiplier = (TILESIZE / 16)
                    
                if multiplier > 2:
                    if materialColor is not None:
                        # dirt
                        self.particles.append(pygameui.ParticleSystem())
                        self.particles[0].particleSpace = "World"
                        
                        self.particles[0].maxLifetime = 3
                        self.particles[0].maxLifetimeUncerainty = 1
                        
                        self.particles[0].startSize = 1
                        self.particles[0].endSize = 0
                        self.particles[0].sizeUncertainty = 1.5
                        
                        self.particles[0].startOpacity = 255
                        self.particles[0].endOpacity = 0
                        
                        self.particles[0].startSpeed = 7.5 * multiplier
                        self.particles[0].endSpeed = 3.75 * multiplier
                        self.particles[0].speedUncertainty = 10
                        
                        self.particles[0].startColor = (103, 77, 53)
                        self.particles[0].endColor = (103, 77, 53)
                        self.particles[0].startColorUncertainty = 10
                        self.particles[0].endColorUncertainty = 10
                        
                        self.particles[0].burstEmission = int(1.5 * multiplier)
                        self.particles[0].burstUncertainty = 2
                        self.particles[0].emissionSpeed = 5 / multiplier
                        self.particles[0].emissionSpeedUncertainty = 0.2
                        self.particles[0].emissionType = "Area"
                        self.particles[0].emissionArcWidth = 360
                        self.particles[0].emissionArea = (20 * multiplier, 20 * multiplier)
                        
                        self.particles[0].xOffset, self.particles[0].yOffset = (5 * multiplier, 5 * multiplier)
                        
                        self.particles[0].size = (1.25 * multiplier, 1.25 * multiplier)
                        
                        # smoke
                        self.particles.append(pygameui.ParticleSystem())
                        self.particles[1].particleSpace = "World"
                        
                        self.particles[1].maxLifetime = 3
                        self.particles[1].maxLifetimeUncerainty = 1
                        
                        self.particles[1].startSize = 0
                        self.particles[1].endSize = 2
                        self.particles[1].sizeUncertainty = 0
                        
                        self.particles[1].startOpacity = 255
                        self.particles[1].endOpacity = 0
                        
                        self.particles[1].startSpeed = 7.5 * multiplier
                        self.particles[1].endSpeed = 1.25 * multiplier
                        self.particles[1].speedUncertainty = 2
                        
                        self.particles[1].startColor = (0, 0, 0)
                        self.particles[1].endColor = (255, 255, 255)
                        self.particles[1].startColorUncertainty = 10
                        self.particles[1].endColorUncertainty = 10
                        
                        self.particles[1].burstEmission = int(0.5 * multiplier)
                        self.particles[1].burstUncertainty = 1
                        self.particles[1].emissionSpeed = 2.8 / multiplier
                        self.particles[1].emissionSpeedUncertainty = 0.2
                        self.particles[1].emissionType = "Area"
                        self.particles[1].emissionArcWidth = 360
                        self.particles[1].emissionArea = (4 * multiplier, 4 * multiplier)
                        
                        self.particles[1].xOffset, self.particles[1].yOffset = (14 * multiplier, 14 * multiplier)
                        
                        self.particles[1].size = (2.5 * multiplier, 2.5 * multiplier)
                        
                        # material
                        self.particles.append(pygameui.ParticleSystem())
                        self.particles[2].particleSpace = "World"
                        
                        self.particles[2].maxLifetime = 3
                        self.particles[2].maxLifetimeUncerainty = 1
                        
                        self.particles[2].startSize = 1
                        self.particles[2].endSize = 0
                        self.particles[2].sizeUncertainty = 1.5
                        
                        self.particles[2].startOpacity = 255
                        self.particles[2].endOpacity = 0
                        
                        self.particles[2].startSpeed = 7.5 * multiplier
                        self.particles[2].endSpeed = 3.75 * multiplier
                        self.particles[2].speedUncertainty = 10
                        
                        self.particles[2].startColor = materialColor
                        self.particles[2].endColor = materialColor
                        self.particles[2].startColorUncertainty = 10
                        self.particles[2].endColorUncertainty = 10
                    
                        self.particles[2].burstEmission = int(0.5 * multiplier)
                        self.particles[2].burstUncertainty = 3
                        self.particles[2].emissionSpeed = 2 / multiplier
                        self.particles[2].emissionSpeedUncertainty = 0.2
                        self.particles[2].emissionType = "Area"
                        self.particles[2].emissionArcWidth = 360
                        self.particles[2].emissionArea = (20 * multiplier, 20 * multiplier)
                        
                        self.particles[2].xOffset, self.particles[0].yOffset = (5 * multiplier, 5 * multiplier)
                        
                        self.particles[2].size = (1.25 * multiplier, 1.25 * multiplier)
            case _:
                raise ValueError("unknown producer type")
        
        self.id = id
        self.z = 1
        
        self.worldPos = worldPos
    
    def destroy(self):
        pygameui.UI.instances.remove(self)
        
        if self.particles is not None:
            for particle in self.particles:
                particle.destroy()
    
    @property
    def x(self):
        return self._x
    
    @x.setter
    def x(self, value):
        self._x = value
        self.rect.x = value
        
        if self.particles is not None:
            for particle in self.particles:
                particle.x = value
    
    @property
    def y(self):
        return self._y
    
    @y.setter
    def y(self, value):
        self._y = value
        self.rect.y = value

        if self.particles is not None:
            for particle in self.particles:
                particle.y = value

class Transport(pygameui.AnimatableSprite):    
    def __init__(self, x, y, id, worldPos, type, speed = 8, bent = False, **kwargs):
        super().__init__(x, y, w = 1 * TILESIZE, h = 1 * TILESIZE, autoAnimate = False, **kwargs)
        
        match type:
            case "BasicConveyor":
                if bent:
                    self.changeImage(_BasicConveyorTurnFrames[0])
                    self.addAnimation("move", *_BasicConveyorTurnFrames)
                else:
                    self.changeImage(_BasicConveyorStraightFrames[0])
                    self.addAnimation("move", *_BasicConveyorStraightFrames)
                    
                self.currentAnimation = "move"
            case "AdvancedConveyor":
                if bent:
                    self.changeImage(_AdvancedConveyorTurnFrames[0])
                    self.addAnimation("supermove", *_AdvancedConveyorTurnFrames)
                else:
                    self.changeImage(_AdvancedConveyorStraightFrames[0])
                    self.addAnimation("supermove", *_AdvancedConveyorStraightFrames)
                    
                self.currentAnimation = "supermove"
            case "SuperConveyor":
                if bent:
                    self.changeImage(_SuperConveyorTurnFrames[0])
                    self.addAnimation("superdupermove", *_SuperConveyorTurnFrames)
                else:
                    self.changeImage(_SuperConveyorStraightFrames[0])
                    self.addAnimation("superdupermove", *_SuperConveyorStraightFrames)
                    
                self.currentAnimation = "superdupermove"
            case _:
                raise ValueError(f"unknown transport type {type!r}")
        
        self.speed = speed
        self.id = id
        self.z = -1
        
        self.worldPos = worldPos
        self.significant = False
        
class Machine(pygameui.AnimatableSprite):
    def __init__(self, x, y, id, worldPos, type, **kwargs):
        self.particles = []
                
        super().__init__(x, y, w = 2 * TILESIZE, h = 2 * TILESIZE, **kwargs)
        
        match type:
            case "BasicFurnace":
                self.changeImage(_BasicFurnaceFrames[0])
                self.addAnimation("cook", *_BasicFurnaceFrames)
                self.startAnimation("cook", 10)
                
                multiplier = (TILESIZE / 16)
                
                if multiplier > 2:
                    # fire
                    self.particles.append(pygameui.ParticleSystem())
                    self.particles[0].particleSpace = "World"
                    #self.particles[0].particleImage = _JoshParticle
                    
                    self.particles[0].maxLifetime = 3
                    self.particles[0].maxLifetimeUncerainty = 1
                    
                    self.particles[0].startSize = 1
                    self.particles[0].endSize = 0
                    self.particles[0].sizeUncertainty = 0.7
                    
                    self.particles[0].startOpacity = 255
                    self.particles[0].endOpacity = 0
                    
                    self.particles[0].startSpeed = 7.5 * multiplier
                    self.particles[0].endSpeed = 3.75 * multiplier
                    self.particles[0].speedUncertainty = 10
                    
                    self.particles[0].startColor = (255, 135, 10)
                    self.particles[0].endColor = (205, 20, 5)
                    self.particles[0].startColorUncertainty = 80
                    self.particles[0].endColorUncertainty = 80
                    
                    self.particles[0].burstEmission = int(1.5 * multiplier)
                    self.particles[0].burstUncertainty = 2
                    self.particles[0].emissionSpeed = 2 / multiplier
                    self.particles[0].emissionSpeedUncertainty = 0.2
                    self.particles[0].emissionType = "Area"
                    self.particles[0].emissionArcWidth = 360
                    self.particles[0].emissionArea = (12 * multiplier, 12 * multiplier)
                    
                    self.particles[0].xOffset, self.particles[0].yOffset = (9 * multiplier, 9 * multiplier)
                    
                    self.particles[0].size = (1.25 * multiplier, 1.25 * multiplier)
                    
                    # smoke
                    self.particles.append(pygameui.ParticleSystem())
                    self.particles[1].particleSpace = "World"
                    #self.particles[1].particleImage = _EldarParticle
                    
                    self.particles[1].maxLifetime = 3
                    self.particles[1].maxLifetimeUncerainty = 1
                    
                    self.particles[1].startSize = 0
                    self.particles[1].endSize = 3
                    self.particles[1].sizeUncertainty = 0
                    
                    self.particles[1].startOpacity = 255
                    self.particles[1].endOpacity = 0
                    
                    self.particles[1].startSpeed = 7.5 * multiplier
                    self.particles[1].endSpeed = 1.25 * multiplier
                    self.particles[1].speedUncertainty = 2
                    
                    self.particles[1].startColor = (0, 0, 0)
                    self.particles[1].endColor = (255, 255, 255)
                    self.particles[1].startColorUncertainty = 10
                    self.particles[1].endColorUncertainty = 10
                    
                    self.particles[1].burstEmission = int(1.5 * multiplier)
                    self.particles[1].burstUncertainty = 2
                    self.particles[1].emissionSpeed = 2 / multiplier
                    self.particles[1].emissionSpeedUncertainty = 0.2
                    self.particles[1].emissionType = "Area"
                    self.particles[1].emissionArcWidth = 360
                    self.particles[1].emissionArea = (12 * multiplier, 12 * multiplier)
                    
                    self.particles[1].xOffset, self.particles[1].yOffset = (9 * multiplier, 9 * multiplier)
                    
                    self.particles[1].size = (2.5 * multiplier, 2.5 * multiplier)
                
            case "BasicPress":
                self.changeImage(_BasicPressFrames[0])
                self.addAnimation("squish", *_BasicPressFrames)
                self.startAnimation("squish", 10)
                
            case "BasicAssembler":
                self.w = 3 * TILESIZE
                self.h = 2 * TILESIZE
                self.changeImage(_BasicAssemblerFrames[0])
                self.addAnimation("assemble", *_BasicAssemblerFrames)
                self.startAnimation("assemble", 10)
                
            case "BasicExtruder":
                self.changeImage(_BasicExtruderFrames[0])
                self.addAnimation("roll", *_BasicExtruderFrames)
                self.startAnimation("roll", 10)
                
            case "BasicCutter":
                self.changeImage(_BasicCutterFrames[0])
                self.addAnimation("slice", *_BasicCutterFrames)
                self.startAnimation("slice", 10)
                
            case "AdvancedFurnace":
                self.changeImage(_AdvancedFurnaceFrames[0])
                self.addAnimation("supercook", *_AdvancedFurnaceFrames)
                self.startAnimation("supercook", 10)
                
                multiplier = (TILESIZE / 16)
                
                if multiplier > 2:
                    self.particles.append(pygameui.ParticleSystem())
                    self.particles[0].particleSpace = "World"
                    #self.particles.particleImage = _JoshParticle
                    
                    self.particles[0].maxLifetime = 6
                    self.particles[0].maxLifetimeUncerainty = 1
                    
                    self.particles[0].startSize = 1
                    self.particles[0].endSize = 0
                    self.particles[0].sizeUncertainty = 0.7
                    
                    self.particles[0].startOpacity = 255
                    self.particles[0].endOpacity = 0
                    
                    self.particles[0].startSpeed = 3.75 * multiplier
                    self.particles[0].endSpeed = 7.5 * multiplier
                    self.particles[0].speedUncertainty = 10
                    
                    self.particles[0].startColor = (50, 255, 100)
                    self.particles[0].endColor = (0, 0, 0)
                    self.particles[0].startColorUncertainty = 50
                    self.particles[0].endColorUncertainty = 20
                    
                    self.particles[0].burstEmission = int(0.5 * multiplier)
                    self.particles[0].burstUncertainty = 2
                    self.particles[0].emissionSpeed = 2 / multiplier
                    self.particles[0].emissionSpeedUncertainty = 0.2
                    self.particles[0].emissionType = "Area"
                    self.particles[0].emissionArcWidth = 360
                    self.particles[0].emissionArea = (12 * multiplier, 12 * multiplier)
                    
                    self.particles[0].xOffset, self.particles[0].yOffset = (8 * multiplier, 8 * multiplier)
                    
                    self.particles[0].size = (1.25 * multiplier, 1.25 * multiplier)
                
            case "AdvancedCutter":
                self.changeImage(_AdvancedCutterFrames[0])
                self.addAnimation("superslice", *_AdvancedCutterFrames)
                self.startAnimation("superslice", 10)
                
            case "SuperCutter":
                self.changeImage(_SuperCutterFrames[0])
                self.addAnimation("superduperslice", *_SuperCutterFrames)
                self.startAnimation("superduperslice", 100)
                
            case _:
                raise ValueError(f"unknown machine type {type!r}")
            
        self.id = id
        self.z = 1
        
        self.worldPos = worldPos
    
    def destroy(self):
        pygameui.UI.instances.remove(self)
        
        if self.particles is not None:
            for particle in self.particles:
                particle.destroy()
    
    @property
    def x(self):
        return self._x
    
    @x.setter
    def x(self, value):
        self._x = value
        self.rect.x = value
        
        if self.particles is not None:
            for particle in self.particles:
                particle.x = value
    
    @property
    def y(self):
        return self._y
    
    @y.setter
    def y(self, value):
        self._y = value
        self.rect.y = value

        if self.particles is not None:
            for particle in self.particles:
                particle.y = value

class Inventory(pygameui.Sprite):
    def __init__(self, x, y, id, worldPos, type, **kwargs):
        super().__init__(x, y, w = 2 * TILESIZE, h = 2 * TILESIZE, **kwargs)
        
        match type:
            case "BasicContainer":
                self.changeImage(_BasicContainerSprite)
            case _:
                raise ValueError(f"unknown inventory type {type!r}")
            
        self.id = id
        self.z = 1
        
        self.worldPos = worldPos

class Router(pygameui.Sprite):
    def __init__(self, x, y, id, worldPos, type, **kwargs):
        super().__init__(x, y, w = 1 * TILESIZE, h = 1 * TILESIZE, **kwargs)
        
        match type:
            case "FourWayDistributor":
                self.changeImage(_FourWayDistributor)
                
            case "TwoWayDistributor":
                self.w = 2 * TILESIZE
                self.h = 1 * TILESIZE
                self.changeImage(_TwoWayDistributor)
            case _:
                raise ValueError(f"unknown router type {type!r}")
            
        self.id = id
        self.z = 1
        
        self.worldPos = worldPos

def addUraniumParticles(object, multiplier):
    object.particles = pygameui.ParticleSystem()
    object.particles.particleSpace = "World"
    #object.particles.particleImage = _EldarParticle
    
    object.particles.maxLifetime = 3
    object.particles.maxLifetimeUncerainty = 1
    
    object.particles.startSize = 1
    object.particles.endSize = 0
    object.particles.sizeUncertainty = 0.7
    
    object.particles.startOpacity = 255
    object.particles.endOpacity = 0
    
    object.particles.startSpeed = 1.25 * multiplier
    object.particles.endSpeed = 5 * multiplier
    object.particles.speedUncertainty = 10
    
    object.particles.startColor = (50, 255, 100)
    object.particles.endColor = (0, 0, 0)
    object.particles.startColorUncertainty = 50
    object.particles.endColorUncertainty = 20
    
    object.particles.burstEmission = int(0.5 * multiplier)
    object.particles.burstUncertainty = 1
    object.particles.emissionSpeed = 2 / multiplier
    object.particles.emissionSpeedUncertainty = 0.2
    object.particles.emissionType = "Area"
    object.particles.emissionArcWidth = 360
    object.particles.emissionArea = (8 * multiplier, 8 * multiplier)

    object.particles.size = (1.25 * multiplier, 1.25 * multiplier)

def addTwinkleParticles(object, multiplier, amount = 1):
    object.particles = pygameui.ParticleSystem()
    object.particles.particleSpace = "Local"
    object.particles.particleImage = _TwinkleParticle
    
    object.particles.maxLifetime = 0.5
    object.particles.maxLifetimeUncerainty = 0.1
    
    object.particles.startSize = 0.8
    object.particles.endSize = 0
    object.particles.sizeUncertainty = 0.7
    
    object.particles.startOpacity = 255
    object.particles.endOpacity = 255
    
    object.particles.startSpeed = 0
    object.particles.endSpeed = 0
    object.particles.speedUncertainty = 0
    
    object.particles.rotationUncertainty = 180
    object.particles.startRotationSpeed = 0
    object.particles.endRotationSpeed = 0
    object.particles.rotationSpeedUncertainty = 200
    
    object.particles.startColor = (255, 255, 255)
    object.particles.endColor = (255, 255, 255)
    object.particles.startColorUncertainty = 0
    object.particles.endColorUncertainty = 0
    
    object.particles.burstEmission = 1
    object.particles.burstUncertainty = 0
    object.particles.emissionSpeed = (2 / multiplier) / amount
    object.particles.emissionSpeedUncertainty = 0.2
    object.particles.emissionType = "Area"
    object.particles.emissionArcWidth = 360
    object.particles.emissionArea = (8 * multiplier, 8 * multiplier)

    object.particles.size = (5 * multiplier, 5 * multiplier)

class Item(pygameui.Sprite):
    def __init__(self, x, y, item, **kwargs):
        self.particles = None
        
        super().__init__(x, y, w = 0.5 * TILESIZE, h = 0.5 * TILESIZE, **kwargs)
        
        match item:
            case fac.Items.Coal:
                self.changeImage(_CoalSprite)
            case fac.Items.Diamond:
                self.changeImage(_DiamondSprite)
                
                multiplier = (TILESIZE / 16)
                
                if multiplier > 2:
                    addTwinkleParticles(self, multiplier)
                    
            case fac.Items.IronOre:
                self.changeImage(_IronOreSprite)
            case fac.Items.CopperOre:
                self.changeImage(_CopperOreSprite)
            case fac.Items.GoldOre:
                self.changeImage(_GoldOreSprite)
            case fac.Items.TitaniumOre:
                self.changeImage(_TitaniumOreSprite)
            case fac.Items.UraniumOre:
                self.changeImage(_UraniumOreSprite)
                
                multiplier = (TILESIZE / 16)
                
                if multiplier > 2:
                    addUraniumParticles(self, multiplier)
            
            case fac.Items.TungstenOre:
                self.changeImage(_TungstenOreSprite)
             
            case fac.Items.SteelIngot:
                self.changeImage(_SteelIngotSprite)
            case fac.Items.IronIngot:
                self.changeImage(_IronIngotSprite)
            case fac.Items.CopperIngot:
                self.changeImage(_CopperIngotSprite)
            case fac.Items.GoldIngot:
                self.changeImage(_GoldIngotSprite)
                
                multiplier = (TILESIZE / 16)
                
                if multiplier > 2:
                    addTwinkleParticles(self, multiplier, 0.5)
                    
            case fac.Items.TitaniumIngot:
                self.changeImage(_TitaniumIngotSprite)
            case fac.Items.TungstenIngot:
                self.changeImage(_TungstenIngotSprite)
                
            case fac.Items.SteelPlate:
                self.changeImage(_SteelPlateSprite)
            case fac.Items.IronPlate:
                self.changeImage(_IronPlateSprite)
            case fac.Items.CopperPlate:
                self.changeImage(_CopperPlateSprite)
            case fac.Items.TitaniumPlate:
                self.changeImage(_TitaniumPlateSprite)
            case fac.Items.ReinforcedPlate:
                self.changeImage(_ReinforcedPlateSprite)
                
            case fac.Items.IronRod:
                self.changeImage(_IronRodSprite)
            case fac.Items.SteelRod:
                self.changeImage(_SteelRodSprite)
            case fac.Items.TitaniumRod:
                self.changeImage(_TitaniumRodSprite)
            case fac.Items.UraniumRod:
                self.changeImage(_UraniumRodSprite)   
                
                multiplier = (TILESIZE / 16)
                
                if multiplier > 2:
                    addUraniumParticles(self, multiplier)
                
            case fac.Items.CopperWire:
                self.changeImage(_CopperWireSprite)
            case fac.Items.GoldWire:
                self.changeImage(_GoldWireSprite)
            
            case fac.Items.SteelFrame:
                self.changeImage(_SteelFrameSprite)
                
            case fac.Items.IronGear:
                self.changeImage(_IronGearSprite)
            case fac.Items.IronScrew:
                self.changeImage(_IronScrewSprite)  
            case fac.Items.IronSpring:
                self.changeImage(_IronSpringSprite)
            case fac.Items.TitantiumGear:
                self.changeImage(_TitaniumGearSprite)
            case fac.Items.TitantiumSpring:
                self.changeImage(_TitaniumSpringSprite)
                
            case fac.Items.SimpleMechanicParts:
                self.changeImage(_SimpleMechanicPartsSprite)
            case fac.Items.AdvancedMechanicParts:
                self.changeImage(_AdvancedMechanicPartsSprite)
                
            case fac.Items.SimpleCircuit:
                self.changeImage(_SimpleCircuitSprite)
            case fac.Items.AdvancedCircuit:
                self.changeImage(_AdvancedCircuitSprite)
                
            case fac.Items.CPU:
                self.changeImage(_CentralProcessingUnit)
                
            case fac.Items.Radar:
                self.changeImage(_RadarSprite)
                
            case _:
                raise ValueError(f"unknown item type {item.name!r}")
            
        self.z = 0
        
        self.item = item
    
    def destroy(self):
        pygameui.UI.instances.remove(self)
        
        if self.particles is not None:
            self.particles.destroy()
    
    @property
    def x(self):
        return self._x
    
    @x.setter
    def x(self, value):
        self._x = value
        self.rect.x = value
        
        if self.particles is not None:
            self.particles.x = value
    
    @property
    def y(self):
        return self._y
    
    @y.setter
    def y(self, value):
        self._y = value
        self.rect.y = value

        if self.particles is not None:
            self.particles.y = value

def lerp(start, end, t):
    return start + (end - start) * t

def worldToSreen(worldPos):
    screenx = (worldPos[0] - cameraPos[0]) * TILESIZE
    screeny = (worldPos[1] - cameraPos[1]) * TILESIZE
    return (screenx, screeny)

def screenToWorld(screenPos):
    worldx = round((screenPos[0] / TILESIZE) + cameraPos[0] - 0.5)
    worldy = round((screenPos[1] / TILESIZE) + cameraPos[1] - 0.5)
    return (worldx, worldy)

def isOffscreen(pos):
    tolerance = (renderDistance + 1) * TILESIZE
    
    # shift by one tile due to position refering to the upperleft of a sprite
    if pos[0] < -tolerance - TILESIZE or pos[0] > winx + tolerance - TILESIZE:
        return True
    if pos[1] < -tolerance - TILESIZE or pos[1] > winy + tolerance - TILESIZE:
        return True
    
    return False

def positionCamera(pos):
    global cameraPos
    cameraPos = pos

def moveCameraUp(amount):
    cameraPos[1] -= amount

def moveCameraDown(amount):
    cameraPos[1] += amount

def moveCameraLeft(amount):
    cameraPos[0] -= amount

def moveCameraRight(amount):
    cameraPos[0] += amount    

def _addComponentSprite(id, sprite):
    visibleSprites.append(sprite)

    if id not in componentSprites:
        componentSprites[id] = []

    componentSprites[id].append(sprite)

def _destroyComponentSprites(id):
    if id not in componentSprites:
        return

    for sprite in componentSprites[id]:
        sprite.destroy()

        if sprite in visibleSprites:
            visibleSprites.remove(sprite)

    del componentSprites[id]

def _addTransportSprite(transport, worldPos, sprite):
    key = (transport.id, worldPos)

    if key in visibleTransportSprites:
        return

    visibleTransportSprites[key] = sprite
    visibleSprites.append(sprite)
    
    visibleTransportsAt[key[1]] = key[0]
    
    occupiedSpaces.add(key[1])

def _unloadOffscreenTransportSprites():
    for key, sprite in list(visibleTransportSprites.items()):

        if isOffscreen(worldToSreen(sprite.worldPos)):
            sprite.destroy()

            if sprite in visibleSprites:
                visibleSprites.remove(sprite)

            del visibleTransportSprites[key]
            del visibleTransportsAt[key[1]]
            occupiedSpaces.remove(key[1])

def destroyTransportSprites(transportid):
    for key, sprite in list(visibleTransportSprites.items()):
        if key[0] == transportid:
            sprite.destroy()
            visibleSprites.remove(sprite)

            pos = key[1]

            del visibleTransportSprites[key]

            if visibleTransportsAt.get(pos) == transportid:
                del visibleTransportsAt[pos]

            occupiedSpaces.discard(pos)

    visibleTransports.discard(transportid)

def _decodeFactoryComponent(factory: fac.Factory, id: int):
    # component to decode is a transport type        
    if id in factory.transports:
        # bent transports bend right, they must be flipped if they turn left
        leftTurns = {
            (fac.Directions.North, fac.Directions.West),
            (fac.Directions.West,  fac.Directions.South),
            (fac.Directions.South, fac.Directions.East),
            (fac.Directions.East,  fac.Directions.North),
        }
        
        transport = factory.transports[id]
        
        previousPos = None
        previousDirection = None
        
        for i, turns in enumerate(transport.turns):
            length = 0
            
            if previousPos is None and previousDirection is None:
                previousPos = turns[0]
                previousDirection = transport.initialDirection
                
            turnPos = turns[0]
            turnDir = turns[1] if len(turns) > 1 else previousDirection
            
            bent = None
            
            # check next direction to see if it lines up, only for the first and last transport
            numTurns = len(transport.turns)
            if numTurns == 1:
                previousDirection = transport.initialDirection
                turnDir = transport.finalDirection
                bent = previousDirection is not turnDir

            elif i == numTurns - 1 or i == 0:
                # check next position if first transport, else check previous
                if i == 0:
                    nextPos = transport.turns[i + 1][0] 

                    dx = nextPos[0] - turnPos[0]
                    dy = nextPos[1] - turnPos[1]

                    if dx > 0:
                        nextDirection = fac.Directions.East
                    elif dx < 0:
                        nextDirection = fac.Directions.West
                    elif dy > 0:
                        nextDirection = fac.Directions.South
                    elif dy < 0:
                        nextDirection = fac.Directions.North
                    
                    bent = transport.initialDirection is not nextDirection
                else:
                    bent = transport.finalDirection is not previousDirection
                
            # make sure transport is a known type and place significant transports
            position = worldToSreen(turnPos)
            key = (transport.id, turnPos)
            
            if not isOffscreen(position) and key not in visibleTransportSprites:
                # check if first or last transport should bend
                if bent is not None:
                    conveyor = Transport(position[0], position[1], id, turnPos, transport.type, speed = transport.speed, bent = bent)
                    conveyor.rotation = previousDirection.value if bent else turnDir.value
                else:
                    conveyor = Transport(position[0], position[1], id, turnPos, transport.type, speed = transport.speed, bent = True if numTurns > 1 else False)
                    conveyor.rotation = previousDirection.value
                
                if (previousDirection, turnDir) in leftTurns:
                    if previousDirection in (fac.Directions.North, fac.Directions.South):
                        conveyor.setFlipped(x = True)
                    else:
                        conveyor.setFlipped(y = True)
                
                # add to visible sprite list
                _addTransportSprite(transport, turnPos, conveyor)
                conveyor.frame = _transportFrameSync
            
            # find length and direction between significant points
            deltaX = turnPos[0] - previousPos[0]
            deltaY = turnPos[1] - previousPos[1]

            dx = abs(deltaX)
            dy = abs(deltaY)

            xDirection = 1 if deltaX > 0 else -1
            yDirection = 1 if deltaY > 0 else -1
            
            length += dx + dy
            
            # place conveyors between significant transports
            for j in range(length - 1):
                if dx > 0:
                    pos = (previousPos[0] + (j + 1) * xDirection, previousPos[1])
                elif dy > 0:
                    pos = (previousPos[0], previousPos[1] + (j + 1) * yDirection)

                screenPos = worldToSreen(pos)
                key = (transport.id, pos)
                
                if not isOffscreen(screenPos) and key not in visibleTransportSprites:
                    conveyor = Transport(screenPos[0], screenPos[1], id, pos, transport.type, speed = transport.speed)
                    conveyor.rotation = previousDirection.value
                    _addTransportSprite(transport, pos, conveyor)
                    conveyor.frame = _transportFrameSync
            
            previousDirection = turnDir
            previousPos = turnPos
    
    # decode for producers
    elif id in factory.producers:
        producer = factory.producers[id]
        pos = producer.position
        
        screenPos = worldToSreen(pos)
        
        if not isOffscreen(screenPos):
            drill = Producer(screenPos[0], screenPos[1], id, pos, producer.type, producer.material.name if producer.material is not None else None)
            drill.rotation = producer.rotation.value
            drill.setFlipped(*producer.flipped)
            _addComponentSprite(id, drill)

            # flip w and h because rotation is stupid
            if (drill.rotation + 90) % 180 == 0:
                drill.w, drill.h = drill.h, drill.w
    
    # decode for machines
    elif id in factory.machines:
        machine = factory.machines[id]
        pos = machine.position
        
        screenPos = worldToSreen(pos)
        
        if not isOffscreen(screenPos):
            furnace = Machine(screenPos[0], screenPos[1], id, pos, machine.type)
            furnace.rotation = machine.rotation.value
            furnace.setFlipped(*machine.flipped)
            _addComponentSprite(id, furnace)
            
            # flip w and h because rotation is stupid
            if (furnace.rotation + 90) % 180 == 0:
                furnace.w, furnace.h = furnace.h, furnace.w
    
    # decode for inventories
    elif id in factory.inventories:
        inventory = factory.inventories[id]
        pos = inventory.position
        
        screenPos = worldToSreen(pos)
        
        if not isOffscreen(screenPos):
            box = Inventory(screenPos[0], screenPos[1], id, pos, inventory.type)
            box.rotation = inventory.rotation.value
            box.setFlipped(*inventory.flipped)
            _addComponentSprite(id, box)
    
            # flip w and h because rotation is stupid
            if (box.rotation + 90) % 180 == 0:
                box.w, box.h = box.h, box.w
    
    # decode for routers
    elif id in factory.routers:
        router = factory.routers[id]
        pos = router.position
        
        screenPos = worldToSreen(pos)
        
        if not isOffscreen(screenPos):
            split = Router(screenPos[0], screenPos[1], id, pos, router.type)
            split.rotation = router.rotation.value
            split.setFlipped(*router.flipped)
            _addComponentSprite(id, split)
            
            # flip w and h because rotation is stupid
            if (split.rotation + 90) % 180 == 0:
                split.w, split.h = split.h, split.w
    
def _renderVisibleItems(factory: fac.Factory):
    global nextVisibleItemid
    
    # render items on conveyorbelts, ensuring only transports whose id is unique has their items rendered
    # this avoids unnecessary multi-rendering
    for transport in factory.transports.values():
        for i, item in enumerate(transport.items):            
            itemType = item[0]
            itemPos = item[1] - 1
            itemid = transport.itemids[i]                
            
            # itemPos is recorded in 'transport space', distance along the trasport
            # 1 transport space unit is equivalent to 0.5 world space
            # lerp between key points to translate it to world space
            
            # find which two key points to lerp from
            startPoint, endPoint, segmentStartDistance = factory.calculateKeyPointsItemIsBetween(transport.id, itemPos)
            
            # find values for lerp
            startx, starty = startPoint
            endx, endy = endPoint
            dx = endx - startx
            dy = endy - starty

            segmentLength = abs(dx) + abs(dy)

            distanceIntoSegment = (itemPos / 2) - segmentStartDistance

            t = distanceIntoSegment / segmentLength if segmentLength > 0 else 0
            
            # get world pos from the lerp and offset it to center
            itemPosWorld = (lerp(startx, endx, t) + 0.25, lerp(starty, endy, t) + 0.25)
            itemPosScreen = worldToSreen(itemPosWorld)
            
            # dont render and destroy if offcreen
            if isOffscreen(itemPosScreen): 
                if itemid in visibleItems:
                    visibleItems[itemid].destroy()
                    del visibleItems[itemid]
                    
                continue
            
            # instantiate visible items if it doesnt already exist visually
            if itemid not in visibleItems:
                visibleItems[itemid] = Item(itemPosScreen[0], itemPosScreen[1], itemType)
            else:
                visibleItems[itemid].x = itemPosScreen[0]
                visibleItems[itemid].y = itemPosScreen[1]
    
        # clean up visible items
        while transport.lastDestroyedid in visibleItems:
            visibleItems[transport.lastDestroyedid].destroy()
            del visibleItems[transport.lastDestroyedid]
            
def _findAllOnscreen(factory: fac.Factory):
    for transport in factory.transports.values():
        for turn in transport.turns:
            position = turn[0]
            offscreen = isOffscreen(worldToSreen(position))

            # append to list of visible transports if any significant point is onscreen
            if not offscreen and transport.id not in visibleTransports:
                visibleTransports.add(transport.id)
                break # ensure copies wont fill up the list

            elif offscreen and transport.id in visibleTransports:
                visibleTransports.remove(transport.id)

    for producer in factory.producers.values():
        offscreen = isOffscreen(worldToSreen(producer.position))

        width, height = producer.size

        if producer.rotation in (fac.Directions.East, fac.Directions.West):
            width, height = height, width

        if not isOffscreen(worldToSreen(producer.position)) and producer.id not in visibleProducers:
            visibleProducers.add(producer.id)

            # add occupied positions
            for x in range(width):
                for y in range(height):
                    pos = (producer.position[0] + x, producer.position[1] + y)
                    occupiedSpaces.add(pos)
                    visibleComponentsAt[pos] = producer.id

        elif offscreen and producer.id in visibleProducers:
            visibleProducers.remove(producer.id)
            _destroyComponentSprites(producer.id)

            # remove occupied positions
            for x in range(width):
                for y in range(height):
                    pos = (producer.position[0] + x, producer.position[1] + y)
                    occupiedSpaces.discard(pos)
                    visibleComponentsAt.pop(pos, None)

    for machine in factory.machines.values():
        offscreen = isOffscreen(worldToSreen(machine.position))

        width, height = machine.size

        if machine.rotation in (fac.Directions.East, fac.Directions.West):
            width, height = height, width

        if not isOffscreen(worldToSreen(machine.position)) and machine.id not in visibleMachines:
            visibleMachines.add(machine.id)

            # add occupied positions
            for x in range(width):
                for y in range(height):
                    pos = (machine.position[0] + x, machine.position[1] + y)
                    occupiedSpaces.add(pos)
                    visibleComponentsAt[pos] = machine.id

        elif offscreen and machine.id in visibleMachines:
            visibleMachines.remove(machine.id)
            _destroyComponentSprites(machine.id)

            # remove occupied positions
            for x in range(width):
                for y in range(height):
                    pos = (machine.position[0] + x, machine.position[1] + y)
                    occupiedSpaces.discard(pos)
                    visibleComponentsAt.pop(pos, None)

    for inventory in factory.inventories.values():
        offscreen = isOffscreen(worldToSreen(inventory.position))

        width, height = inventory.size

        if inventory.rotation in (fac.Directions.East, fac.Directions.West):
            width, height = height, width

        if not offscreen and inventory.id not in visibleInventories:
            visibleInventories.add(inventory.id)

            # add occupied positions
            for x in range(width):
                for y in range(height):
                    pos = (inventory.position[0] + x, inventory.position[1] + y)
                    occupiedSpaces.add(pos)
                    visibleComponentsAt[pos] = inventory.id

        elif offscreen and inventory.id in visibleInventories:
            visibleInventories.remove(inventory.id)
            _destroyComponentSprites(inventory.id)

            # remove occupied positions
            for x in range(width):
                for y in range(height):
                    pos = (inventory.position[0] + x, inventory.position[1] + y)
                    occupiedSpaces.discard(pos)
                    visibleComponentsAt.pop(pos, None)   

    for router in factory.routers.values():
        offscreen = isOffscreen(worldToSreen(router.position))

        width, height = router.size

        if router.rotation in (fac.Directions.East, fac.Directions.West):
            width, height = height, width

        if not offscreen and router.id not in visibleRouters:
            visibleRouters.add(router.id)

            # add occupied positions
            for x in range(width):
                for y in range(height):
                    pos = (router.position[0] + x, router.position[1] + y)
                    occupiedSpaces.add(pos)
                    visibleComponentsAt[pos] = router.id

        elif offscreen and router.id in visibleRouters:
            visibleRouters.remove(router.id)
            _destroyComponentSprites(router.id)

            # remove occupied positions
            for x in range(width):
                for y in range(height):
                    pos = (router.position[0] + x, router.position[1] + y)
                    occupiedSpaces.discard(pos)
                    visibleComponentsAt.pop(pos, None)      
       
def decreaseTileSize() -> bool:
    """returns true if tiles were resized"""
    
    global TILESIZE
    
    if TILESIZE > 16:
        TILESIZE -= 16
        return True
    else:
        return False

def increaseTileSize() -> bool:
    """returns true if tiles were resized"""
        
    global TILESIZE
    
    if TILESIZE < 64:
        TILESIZE += 16
        return True
    else:
        return False

def getTileSize():
    return TILESIZE

def clearVisibleComponents():
    sprites = (set(visibleSprites) | set(visibleItems.values()) | set(visibleTransportSprites.values()))

    for sprite in sprites:
        sprite.destroy()

    visibleSprites.clear()
    visibleItems.clear()
    componentSprites.clear()
    visibleTransportSprites.clear()

    visibleTransports.clear()
    visibleMachines.clear()
    visibleProducers.clear()
    visibleInventories.clear()
    visibleRouters.clear()

    visibleTransportsAt.clear()
    visibleComponentsAt.clear()
    occupiedSpaces.clear()

def decodeAndRender(factory: fac.Factory, dt = 0, moved = False, forceRender = False):
    """render all factory components onscreen"""
    global cameraPos, lastCameraPos, renderDistance, _transportFrameSync
    
    render = dist(cameraPos, lastCameraPos) >= renderDistance
    
    if render or forceRender:
        _findAllOnscreen(factory)
            
        for producerid in visibleProducers:
            if producerid not in componentSprites:
                _decodeFactoryComponent(factory, producerid)
            
        for machineid in visibleMachines:
            if machineid not in componentSprites:
                _decodeFactoryComponent(factory, machineid)
        
        for inventoryid in visibleInventories:
            if inventoryid not in componentSprites:
                _decodeFactoryComponent(factory, inventoryid)
        
        for routerid in visibleRouters:
                if routerid not in componentSprites:
                    _decodeFactoryComponent(factory, routerid)
        
        lastCameraPos = copy(cameraPos)
    
    # check if camera moved, move everything
    if moved or forceRender:
        _unloadOffscreenTransportSprites()
        
        for transport in factory.transports.values():
            _decodeFactoryComponent(factory, transport.id)
        
        for component in visibleSprites:
            component.x, component.y = worldToSreen(component.worldPos)
        
        pygameui.ParticleSystem.worldRelativeTo = (cameraPos[0] * TILESIZE, cameraPos[1] * TILESIZE)
    
    _renderVisibleItems(factory)
    
    # animate transports based on one time to keep them synced 
    if not forceRender:
        _transportFrameSync += dt
        
    for transport in visibleTransportSprites.values():
        frames = transport.animations[transport.currentAnimation]
        fps = transport.speed * 8
        frame = int(_transportFrameSync * fps) % len(frames)
        transport.image = transport.animations[transport.currentAnimation][frame]
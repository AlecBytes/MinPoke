"""Original place labels and conditions for machine and tutor sources.

Every row annotates one grant that import_sources.py extracts from the pinned
references. Columns: reference map | machines or tutor moves | kind | place |
area ID | condition [| repeat]. Prices always come from the references.
"""

GEN1 = """
PewterGym|TM34|gym|Pewter Gym||Defeat Brock.
CeruleanGym|TM11|gym|Cerulean Gym|cerulean-city|Defeat Misty.
VermilionGym|TM24|gym|Vermilion Gym|vermilion-city|Defeat Lt. Surge.
CeladonGym|TM21|gym|Celadon Gym|celadon-city|Defeat Erika.
FuchsiaGym|TM06|gym|Fuchsia Gym|fuchsia-city|Defeat Koga.
SaffronGym|TM46|gym|Saffron Gym||Defeat Sabrina.
CinnabarGym|TM38|gym|Cinnabar Gym|cinnabar-island|Defeat Blaine.
ViridianGym|TM27|gym|Viridian Gym|viridian-city|Defeat Giovanni.
MtMoon1F|TM12|found|Mt. Moon 1F|mt-moon-1f|
MtMoonB2F|TM01|found|Mt. Moon B2F|mt-moon-b2f|
PokemonMansionB1F|TM14,TM22|found|Pokemon Mansion B1F|pokemon-mansion-b1f|
PowerPlant|TM25,TM33|found|Power Plant|power-plant|
RocketHideoutB2F|TM07|found|Rocket Hideout B2F||Below the Celadon Game Corner.
RocketHideoutB3F|TM10|found|Rocket Hideout B3F||Below the Celadon Game Corner.
RocketHideoutB4F|TM02|found|Rocket Hideout B4F||Below the Celadon Game Corner.
Route12|TM16|found|Route 12|route-12|
Route15|TM20|found|Route 15|route-15|
Route24|TM45|found|Route 24|route-24|
Route25|TM19|found|Route 25|route-25|
Route4|TM04|found|Route 4|route-4|
Route9|TM30|found|Route 9|route-9|
SafariZoneEast|TM37|found|Safari Zone East|safari-zone-east|
SafariZoneNorth|TM40|found|Safari Zone North|safari-zone-north|
SafariZoneWest|TM32|found|Safari Zone West|safari-zone-west|
SilphCo10F|TM26|found|Silph Co. 10F||
SilphCo5F|TM09|found|Silph Co. 5F||
SilphCo7F|TM03|found|Silph Co. 7F|silph-co-7f|
SSAnne1FRooms|TM08|found|S.S. Anne 1F cabin||Before the ship sails.
SSAnneB1FRooms|TM44|found|S.S. Anne B1F cabin||Before the ship sails.
VictoryRoad1F|TM43|found|Victory Road 1F|victory-road-1f|
VictoryRoad2F|TM05,TM17|found|Victory Road 2F|victory-road-2f|
VictoryRoad3F|TM47|found|Victory Road 3F|victory-road-3f|
CeladonCity|TM41|gift|Celadon City|celadon-city|Talk to the old man.
CeladonMart3F|TM18|gift|Celadon Mart 3F|celadon-city|Talk to the clerk.
CeladonMartRoof|TM13|gift|Celadon Mart roof|celadon-city|Give the thirsty girl a Fresh Water.
CeladonMartRoof|TM48|gift|Celadon Mart roof|celadon-city|Give the thirsty girl a Soda Pop.
CeladonMartRoof|TM49|gift|Celadon Mart roof|celadon-city|Give the thirsty girl a Lemonade.
CeruleanCity|TM28|gift|Cerulean City|cerulean-city|Defeat the Rocket behind the robbed house.
CinnabarLabMetronomeRoom|TM35|gift|Cinnabar Lab|cinnabar-island|Talk to the scientist.
CopycatsHouse2F|TM31|gift|Copycat's house, Saffron||Give Copycat a Poke Doll.
MrPsychicsHouse|TM29|gift|Mr. Psychic's, Saffron||Talk to Mr. Psychic.
Route12Gate2F|TM39|gift|Route 12 gate 2F|route-12|Talk to the girl upstairs.
Route16FlyHouse|HM02|gift|Route 16 house|route-16|Talk to the girl. Cut is needed to reach the house.
Route2Gate|HM05|gift|Route 2 gate|route-2|Own 10 species, then talk to Oak's aide.
SafariZoneSecretHouse|HM03|gift|Safari Zone secret house|safari-zone-west|Reach the house before the Safari Game ends.
SilphCo2F|TM36|gift|Silph Co. 2F||Talk to the Silph worker.
SSAnneCaptainsRoom|HM01|gift|S.S. Anne captain||Help the captain before the ship sails.
ViridianCity|TM42|gift|Viridian City|viridian-city|Talk to the sleepy fisher.
WardensHouse|HM04|gift|Warden's house, Fuchsia|fuchsia-city|Return the Gold Teeth found in the Safari Zone.
CeladonMart2F|TM01,TM02,TM05,TM07,TM09,TM17,TM32,TM33,TM37|shop|Celadon Mart 2F|celadon-city|
PrizeRoom|TM15,TM23,TM50|coins|Celadon Game Corner|celadon-game-corner|Prize room. Coin Case needed.
"""

GEN2 = """
VioletGym|TM31|gym|Violet Gym|violet-city|Defeat Falkner.
AzaleaGym|TM49|gym|Azalea Gym|azalea-town|Defeat Bugsy.
GoldenrodGym|TM45|gym|Goldenrod Gym|goldenrod-city|Defeat Whitney.
EcruteakGym|TM30|gym|Ecruteak Gym|ecruteak-city|Defeat Morty.
CianwoodGym|TM01|gym|Cianwood Gym|cianwood-city|Defeat Chuck.
OlivineGym|TM23|gym|Olivine Gym|olivine-city|Defeat Jasmine.
MahoganyGym|TM16|gym|Mahogany Gym||Defeat Pryce.
CeladonGym|TM19|gym|Celadon Gym|celadon-city|Defeat Erika.
FuchsiaGym|TM06|gym|Fuchsia Gym|fuchsia-city|Defeat Janine.
BurnedTowerB1F|TM20|found|Burned Tower B1F|burned-tower-b1f|
DarkCaveBlackthornEntrance|TM13|found|Dark Cave, Blackthorn side|dark-cave-blackthorn-entrance|
GoldenrodUndergroundWarehouse|TM35|found|Goldenrod Warehouse|goldenrod-city|Underground. Past the Basement Key door.
IcePath1F|HM07|found|Ice Path 1F|ice-path-1f|
IcePathB2FBlackthornSide|TM44|found|Ice Path B2F|ice-path-b2f-blackthorn-side|Blackthorn side.
LakeOfRage|TM43|found|Lake of Rage|lake-of-rage|
MountMortar2FInside|TM40|found|Mt. Mortar 2F|mount-mortar-2f-inside|
NationalPark|TM28|found|National Park|national-park|
OlivineLighthouse5F|TM34|found|Olivine Lighthouse 5F|olivine-city|
RockTunnel1F|TM47|found|Rock Tunnel 1F|rock-tunnel-1f|
Route27|TM22|found|Route 27|route-27|
Route35|TM04|found|Route 35|route-35|
SlowpokeWellB2F|TM18|found|Slowpoke Well B2F|slowpoke-well-b2f|
TeamRocketBaseB2F|TM46|found|Rocket Base B2F|rocket-base-b2f|
UnionCaveB1F|TM39|found|Union Cave B1F|union-cave-b1f|
VictoryRoad|TM26|found|Victory Road|victory-road|
CeladonMansionRoofHouse|TM03|gift|Celadon Mansion roof|celadon-city|Talk to the man in the roof house at night.
CianwoodCity|HM02|gift|Cianwood City|cianwood-city|Defeat Chuck, then talk to his wife.
DanceTheater|HM03|gift|Dance Theater, Ecruteak|ecruteak-city|Defeat all five Kimono Girls.
IlexForest|HM01|gift|Ilex Forest|ilex-forest|Return the lost Farfetch'd.
IlexForest|TM02|gift|Ilex Forest|ilex-forest|Talk to the Headbutt man.
LakeOfRageHiddenPowerHouse|TM10|gift|Lake of Rage house|lake-of-rage|Talk to the man inside.
MrPsychicsHouse|TM29|gift|Mr. Psychic's, Saffron||Talk to Mr. Psychic.
OlivineCafe|HM04|gift|Olivine Cafe|olivine-city|Talk to the sailor.
RadioTower3F|TM11|gift|Goldenrod Radio Tower 3F|goldenrod-city|Clear Team Rocket from the tower first.
Route27SandstormHouse|TM37|gift|Route 27 house|route-27|Lead with a Pokemon that has 150+ happiness.
Route28SteelWingHouse|TM47|gift|Route 28 house|route-28|Talk to the celebrity inside.
Route31|TM50|gift|Route 31|route-31|Deliver Kenya with its mail to the sleepy man.
Route32|TM05|gift|Route 32|route-32|Talk to the Roar man.
Route36|TM08|gift|Route 36|route-36|Clear Sudowoodo first.
Route39Farmhouse|TM13|gift|Moomoo Farm, Route 39|route-39|Heal the sick Miltank first.
Route43Gate|TM36|gift|Route 43 gate|route-43|Talk to the guard after Team Rocket leaves.
SproutTower3F|HM05|gift|Sprout Tower 3F|sprout-tower-3f|Defeat Sage Li.
TeamRocketBaseB2F|HM06|gift|Rocket Base B2F|rocket-base-b2f|Lance gives it after the Electrode are beaten.
ViridianCity|TM42|gift|Viridian City|viridian-city|Talk to the sleepy fisher.
GoldenrodDeptStore5F|TM27|gift|Goldenrod Dept Store 5F|goldenrod-dept-store-5f|Sunday: lead with a Pokemon that has 150+ happiness.|weekly
GoldenrodDeptStore5F|TM21|gift|Goldenrod Dept Store 5F|goldenrod-dept-store-5f|Sunday: lead with a Pokemon below 50 happiness.|weekly
Goldenrod5F|TM33,TM41,TM48|shop|Goldenrod Dept Store 5F|goldenrod-dept-store-5f|
Goldenrod5F|TM02|shop|Goldenrod Dept Store 5F|goldenrod-dept-store-5f|Sold after the Headbutt gift in Ilex Forest.
Goldenrod5F|TM08|shop|Goldenrod Dept Store 5F|goldenrod-dept-store-5f|Sold after the Rock Smash gift on Route 36.
Celadon3F|TM10,TM11,TM17,TM18,TM37|shop|Celadon Dept Store 3F|celadon-city|
GoldenrodGameCorner|TM14,TM25,TM38|coins|Goldenrod Game Corner|goldenrod-game-corner|Coin Case needed.
CeladonGameCornerPrizeRoom|TM15,TM29,TM32|coins|Celadon Game Corner|celadon-game-corner|Prize room. Coin Case needed.
TimeCapsule|TM09|trade|Time Capsule trade||Abra caught in Red, Blue or Yellow hold TM09.
TimeCapsule|TM33|trade|Time Capsule trade||Goldeen, Horsea, Krabby and Staryu caught in Gen I hold TM33.
TimeCapsule|TM43|trade|Time Capsule trade||Nidoran♀ and Nidoran♂ caught in Gen I hold TM43.
"""

GOLD = """
DragonsDenB1F|TM24|gym|Dragon's Den B1F|dragons-den-b1f|Defeat Clair, then get the Dragon Fang in the den.
BlackthornGym1F|TM24|gym|Blackthorn Gym|blackthorn-city|Talk to Clair here if your Pack was full in the den.
PowerPlant|TM07|gift|Power Plant||Return the Machine Part to the manager.
Route34IlexForestGate|TM12|gift|Ilex Forest north gate|route-34|Talk to the teacher.
"""

CRYSTAL = """
DragonsDenB1F|TM24|gym|Dragon's Den B1F|dragons-den-b1f|Defeat Clair and pass the Dragon Shrine test.
BlackthornGym1F|TM24|gym|Blackthorn Gym|blackthorn-city|Talk to Clair here if your Pack was full in the den.
PowerPlant|TM07|gift|Power Plant|power-plant|Return the Machine Part to the manager.
Route34IlexForestGate|TM12|gift|Ilex Forest north gate|route-34|Talk to the teacher. Not while the forest is restless.
GoldenrodCity|flamethrower,thunderbolt,ice-beam|tutor|Goldenrod City|goldenrod-city|After the Elite Four. Wed and Sat, once a day. Coin Case needed.|repeatable
"""

RSE = """
RustboroCity_Gym|TM39|gym|Rustboro Gym|834|Defeat Roxanne.
DewfordTown_Gym|TM08|gym|Dewford Gym|433|Defeat Brawly.
MauvilleCity_Gym|TM34|gym|Mauville Gym||Defeat Wattson.
LavaridgeTown_Gym_1F|TM50|gym|Lavaridge Gym|787|Defeat Flannery.
PetalburgCity_Gym|TM42|gym|Petalburg Gym|350|Defeat Norman.
FortreeCity_Gym|TM40|gym|Fortree Gym|1321|Defeat Winona.
MossdeepCity_Gym|TM04|gym|Mossdeep Gym|353|Defeat Tate and Liza.
AbandonedShip_HiddenFloorRooms|TM18|found|Abandoned Ship hidden rooms|389|Dive is needed.
AbandonedShip_Room_B1F|TM13|found|Abandoned Ship B1F|389|
FieryPath|TM06|found|Fiery Path|367|Strength is needed.
MeteorFalls_1F_1R|TM23|found|Meteor Falls 1F|356|
MeteorFalls_B1F_2R|TM02|found|Meteor Falls B1F back room|359|Surf and Waterfall are needed.
MtPyre_6F|TM30|found|Mt. Pyre 6F|373|
MtPyre_Exterior|TM48|found|Mt. Pyre exterior|374|
Route111|TM37|found|Route 111 desert|403|Go-Goggles needed.
Route115|TM01|found|Route 115|407|
SafariZone_Northwest|TM22|found|Safari Zone northwest|429|Mach Bike needed.
ScorchedSlab|TM11|found|Scorched Slab, Route 120||
SeafloorCavern_Room9|TM26|found|Seafloor Cavern|376|Deepest room.
ShoalCave_LowTideIceRoom|TM07|found|Shoal Cave ice room|1206|Visit at low tide.
VictoryRoad_B1F|TM29|found|Victory Road B1F|383|
Route113|TM32|hidden|Route 113|405|Not visible on the map. The Itemfinder helps.
DewfordTown_Hall|TM36|gift|Dewford Hall|433|Defeat Norman, then talk to the Sludge Bomb man.
PacifidlogTown_House2|TM27|gift|Pacifidlog house|434|Lead with a Pokemon that has 150+ friendship.|weekly
PacifidlogTown_House2|TM21|gift|Pacifidlog house|434|Lead with a Pokemon below 50 friendship.|weekly
FortreeCity_House2|TM10|gift|Fortree house|1321|Guess which hand holds the coin three times in a row.
GraniteCave_StevensRoom|TM47|gift|Granite Cave, Steven||Deliver the Letter to Steven.
LilycoveCity_House2|TM44|gift|Lilycove house|352|Talk to the sleepy man.
MauvilleCity|TM24|gift|Mauville City||Switch off the New Mauville generator for Wattson.
Route104|TM09|gift|Route 104|396|Talk to the boy.
Route110_TrickHouseEnd|TM12|gift|Trick House, Route 110|402|Solve the fifth puzzle. Six badges needed.
Route114|TM05|gift|Route 114|406|Talk to the gentleman.
Route114_FossilManiacsHouse|TM28|gift|Fossil Maniac's house|406|On Route 114. Talk to the boy inside.
Route123|TM19|gift|Route 123|415|Show the girl a Grass type in your party.
SlateportCity_OceanicMuseum_1F|TM46|gift|Oceanic Museum, Slateport|351|Talk to the remaining grunt.
SootopolisCity_House1|TM31|gift|Sootopolis house|354|Talk to the Black Belt.
SSTidalRooms|TM49|gift|S.S. Tidal cabin||Talk to the passenger.
RustboroCity_CuttersHouse|HM01|gift|Cutter's house, Rustboro|834|Talk to the Cutter.
Route119|HM02|gift|Route 119|411|Defeat your rival.
PetalburgCity_WallysHouse|HM03|gift|Wally's house, Petalburg|350|Defeat Norman.
RusturfTunnel|HM04|gift|Rusturf Tunnel|360|Clear the rocks with Rock Smash.
GraniteCave_1F|HM05|gift|Granite Cave 1F|361|Talk to the hiker.
MauvilleCity_House1|HM06|gift|Mauville house||Talk to the man inside.
LilycoveCity_DepartmentStore_4F|TM14,TM15,TM16,TM17,TM20,TM25,TM33,TM38|shop|Lilycove Dept Store 4F|352|
SlateportCity|TM10,TM43|shop|Slateport market|351|Opens after the Secret Power gift on Route 111.
MauvilleCity_GameCorner|TM13,TM24,TM29,TM32,TM35|coins|Mauville Game Corner||Coin Case needed.
SecretPower|TM43|gift|Route 111|403|Talk to the Secret Power man.
"""

RS = """
SootopolisCity_Gym_1F|TM03|gym|Sootopolis Gym|354|Defeat Wallace.
CaveOfOrigin_B3F|HM07|found|Cave of Origin B3F|381|
FallarborTown_House1|TM27|gift|Prof. Cozmo's, Fallarbor||Give Prof. Cozmo the Meteorite.
SlateportCity_ContestHall|TM41|gift|Slateport Contest Hall|351|Talk to the sailor.
VerdanturfTown_ContestLobby|TM45|gift|Verdanturf Contest Hall||Talk to the girl in the lobby.
MossdeepCity_StevensHouse|HM08|gift|Steven's house, Mossdeep|769|Visit Steven at home.
"""

EMERALD = """
SootopolisCity_Gym_1F|TM03|gym|Sootopolis Gym|354|Defeat Juan.
SootopolisCity|HM07|gift|Sootopolis City|354|Talk to Wallace once Rayquaza ends the crisis.
FallarborTown_CozmosHouse|TM27|gift|Prof. Cozmo's, Fallarbor||Give Prof. Cozmo the Meteorite.
SlateportCity_BattleTentLobby|TM41|gift|Slateport Battle Tent|351|Talk to the sailor in the lobby.
VerdanturfTown_BattleTentLobby|TM45|gift|Verdanturf Battle Tent||Talk to the girl in the lobby.
MossdeepCity_StevensHouse|HM08|gift|Steven's house, Mossdeep|769|Beat Team Magma at the Space Center.
PickupRare|TM44|pickup|Pickup ability||1% of Pickup finds at Lv 51-70.
PickupRare|TM01|pickup|Pickup ability||1% of Pickup finds at Lv 71-90.
PickupRare|TM26|pickup|Pickup ability||1% of Pickup finds at Lv 91-100.
QuizLady|TM15|prize|Lilycove Pokemon Center|352|Quiz Lady prize in some saves. New quizzes need record mixing.
TrainerHill|TM11|prize|Trainer Hill, Route 111|403|After the Hall of Fame. Clear Normal mode in under 12 minutes.
TrainerHill|TM19|prize|Trainer Hill, Route 111|403|After the Hall of Fame. Clear Unique mode in under 12 minutes.
TrainerHill|TM31|prize|Trainer Hill, Route 111|403|After the Hall of Fame. Clear Expert mode in under 12 minutes.
SlateportCity_PokemonFanClub|swagger|tutor|Slateport Fan Club|351|
MauvilleCity|rollout|tutor|Mauville City||
VerdanturfTown_PokemonCenter_1F|fury-cutter|tutor|Verdanturf Pokemon Center||
LavaridgeTown_House|mimic|tutor|Lavaridge house|787|
FallarborTown_Mart|metronome|tutor|Fallarbor Poke Mart||
FortreeCity_House2|sleep-talk|tutor|Fortree house|1321|
LilycoveCity_DepartmentStoreRooftop|substitute|tutor|Lilycove Dept Store roof|352|
MossdeepCity|dynamic-punch|tutor|Mossdeep City|353|
SootopolisCity_PokemonCenter_1F|double-edge|tutor|Sootopolis Pokemon Center|354|
PacifidlogTown_PokemonCenter_1F|explosion|tutor|Pacifidlog Pokemon Center|434|
BattleFrontier_Lounge7|soft-boiled,seismic-toss,dream-eater,mega-punch,mega-kick,body-slam,rock-slide,counter,thunder-wave,swords-dance|tutor|Battle Frontier lounge|809|Left tutor.|repeatable
BattleFrontier_Lounge7|defense-curl,snore,mud-slap,swift,icy-wind,endure,psych-up,ice-punch,thunder-punch,fire-punch|tutor|Battle Frontier lounge|809|Right tutor.|repeatable
"""

FRLG = """
PewterCity_Gym|TM39|gym|Pewter Gym||Defeat Brock.
CeruleanCity_Gym|TM03|gym|Cerulean Gym|281|Defeat Misty.
VermilionCity_Gym|TM34|gym|Vermilion Gym|282|Defeat Lt. Surge.
CeladonCity_Gym|TM19|gym|Celadon Gym|283|Defeat Erika.
FuchsiaCity_Gym|TM06|gym|Fuchsia Gym|284|Defeat Koga.
SaffronCity_Gym|TM04|gym|Saffron Gym||Defeat Sabrina.
CinnabarIsland_Gym|TM38|gym|Cinnabar Gym|279|Defeat Blaine.
ViridianCity_Gym|TM26|gym|Viridian Gym|280|Defeat Giovanni.
FiveIsland_RocketWarehouse|TM36|found|Rocket Warehouse||On Five Island. Two passwords are needed.
FourIsland_IcefallCave_1F|HM07|found|Icefall Cave 1F|497|
MtMoon_1F|TM09|found|Mt. Moon 1F|290|
MtMoon_B2F|TM46|found|Mt. Moon B2F|327|
PokemonMansion_B1F|TM14,TM22|found|Pokemon Mansion B1F|344|
PowerPlant|TM17,TM25|found|Power Plant|330|
RocketHideout_B2F|TM12|found|Rocket Hideout B2F||Below the Celadon Game Corner.
RocketHideout_B3F|TM21|found|Rocket Hideout B3F||Below the Celadon Game Corner.
RocketHideout_B4F|TM49|found|Rocket Hideout B4F||Below the Celadon Game Corner.
Route12|TM48|found|Route 12|276|
Route15|TM18|found|Route 15|308|
Route24|TM45|found|Route 24|314|
Route25|TM43|found|Route 25|315|
Route4|TM05|found|Route 4|298|
Route9|TM40|found|Route 9|303|
SSAnne_1F_Room2|TM31|found|S.S. Anne 1F cabin|461|Before the ship sails.
SSAnne_B1F_Room2|TM44|found|S.S. Anne B1F cabin|461|Before the ship sails.
SafariZone_East|TM11|found|Safari Zone east|346|
SafariZone_North|TM47|found|Safari Zone north|347|
SafariZone_West|TM32|found|Safari Zone west|348|
SilphCo_4F|TM41|found|Silph Co. 4F||
SilphCo_5F|TM01|found|Silph Co. 5F||
SilphCo_7F|TM08|found|Silph Co. 7F|764|
VictoryRoad_1F|TM02|found|Victory Road 1F|331|
VictoryRoad_2F|TM07,TM37|found|Victory Road 2F|332|
VictoryRoad_3F|TM50|found|Victory Road 3F|333|
CeruleanCity|TM28|gift|Cerulean City|281|Defeat the Rocket behind the robbed house.
FiveIsland_MemorialPillar|TM42|gift|Memorial Pillar|520|Leave a Lemonade at the memorial.
Route12_NorthEntrance_2F|TM27|gift|Route 12 north gate 2F|276|Talk to the girl upstairs.
SaffronCity_MrPsychicsHouse|TM29|gift|Mr. Psychic's, Saffron||Talk to Mr. Psychic.
CeladonCity_DepartmentStore_Roof|TM16|gift|Celadon Dept Store roof|283|Give the thirsty girl a Fresh Water.
CeladonCity_DepartmentStore_Roof|TM20|gift|Celadon Dept Store roof|283|Give the thirsty girl a Soda Pop.
CeladonCity_DepartmentStore_Roof|TM33|gift|Celadon Dept Store roof|283|Give the thirsty girl a Lemonade.
SSAnne_CaptainsOffice|HM01|gift|S.S. Anne captain|461|Help the captain before the ship sails.
Route16_House|HM02|gift|Route 16 house|309|Talk to the girl. Cut is needed to reach the house.
SafariZone_SecretHouse|HM03|gift|Safari Zone secret house|348|Reach the house before the Safari Game ends.
FuchsiaCity_WardensHouse|HM04|gift|Warden's house, Fuchsia|284|Return the Gold Teeth found in the Safari Zone.
Route2_EastBuilding|HM05|gift|Route 2 east building||Own 10 species, then talk to Oak's aide.
OneIsland_KindleRoad_EmberSpa|HM06|gift|Ember Spa, Kindle Road|512|Talk to the old man.
CeladonCity_DepartmentStore_2F|TM05,TM15,TM28,TM31,TM43,TM45|shop|Celadon Dept Store 2F|283|
CeladonCity_GameCorner_PrizeRoom|TM13,TM23,TM24,TM30,TM35|coins|Celadon Prize Corner|1300|Coin Case needed.
Pickup|TM10|pickup|Pickup ability||5% of Pickup finds at any level.
VictoryRoad_2F|double-edge|tutor|Victory Road 2F|332|
SilphCo_2F|thunder-wave|tutor|Silph Co. 2F||
RockTunnel_B1F|rock-slide|tutor|Rock Tunnel B1F|293|
MtEmber_Exterior|explosion|tutor|Mt. Ember exterior|488|
Route4|mega-punch,mega-kick|tutor|Route 4|298|
ViridianCity|dream-eater|tutor|Viridian City|280|
CeladonCity|soft-boiled|tutor|Celadon City|283|
FuchsiaCity|substitute|tutor|Fuchsia City|284|
SevenIsland|swords-dance|tutor|Seven Island||
PewterCity_Museum_1F|seismic-toss|tutor|Pewter Museum 1F||
CeladonCity_DepartmentStore_3F|counter|tutor|Celadon Dept Store 3F|283|
CinnabarIsland_PokemonLab_ResearchRoom|metronome|tutor|Cinnabar Lab|833|Research room.
SaffronCity_CopycatsHouse_2F|mimic|tutor|Copycat's house, Saffron||Costs one Poke Doll.
FourIsland_House1|body-slam|tutor|Four Island house|562|
TwoIsland_CapeBrink_House|frenzy-plant|tutor|Cape Brink house|514|Lead with Venusaur at maximum friendship.
TwoIsland_CapeBrink_House|blast-burn|tutor|Cape Brink house|514|Lead with Charizard at maximum friendship.
TwoIsland_CapeBrink_House|hydro-cannon|tutor|Cape Brink house|514|Lead with Blastoise at maximum friendship.
"""

LABELS = {
    **dict.fromkeys(("red", "blue", "yellow"), GEN1),
    **dict.fromkeys(("gold", "silver"), GEN2 + GOLD), "crystal": GEN2 + CRYSTAL,
    **dict.fromkeys(("ruby", "sapphire"), RSE + RS), "emerald": RSE + EMERALD,
    **dict.fromkeys(("firered", "leafgreen"), FRLG),
}

# Grants in the references that are not separate sources.
EXCLUDED = {
    ("NationalParkBugContest", "TM28", "found"): "Same ball and event flag as National Park",
    ("Route110_TrickHouseEntrance", "TM12", "gift"): "Same reward, kept for later when the bag was full",
    ("MossdeepCity_StevensHouse", "HM08", "found"): "Shown after the Hall of Fame only without Dive, which the story requires",
}

# Machines in the compatibility tables that have no source in the edition.
UNAVAILABLE = {
    **dict.fromkeys(("firered", "leafgreen"), {"dive": "HM08 cannot be obtained in this edition."}),
}

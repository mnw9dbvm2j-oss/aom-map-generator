// AoM MapForge generated random map script
// Target: Age of Mythology: Extended Edition
// Coordinates use a 0-100 design grid converted to rm fraction coordinates.
// Object and terrain names are loaded from templates/aom_objects.txt and templates/aom_terrains.txt.

void main(void)
{
   // Map: generated_test
   int numPlayers = rmGetNumberPlayers();
   rmSetStatusText("AoM MapForge: initializing", 0.01);
   int mapSize = 260;
   if (cNumberNonGaiaPlayers > 4) mapSize = 300;
   if (cNumberNonGaiaPlayers > 6) mapSize = 340;
   rmSetMapSize(mapSize, mapSize);
   rmTerrainInitialize("GrassA", 0.0);
   rmSetLightingSet("default");

   // Fixed player starts translated from the 0-100 layout.
   if (numPlayers >= 1) rmSetPlayerLocation(1, 0.200, 0.500);
   if (numPlayers >= 2) rmSetPlayerLocation(2, 0.800, 0.500);

   // main land: 기본 평지
   int terrainArea1 = rmCreateArea("main land");
   rmSetAreaLocation(terrainArea1, 0.500, 0.500);
   rmSetAreaSize(terrainArea1, 0.1500, 0.1500);
   rmSetAreaTerrainType(terrainArea1, "GrassA");
   rmSetAreaCoherence(terrainArea1, 0.65);

   // west hills: 서쪽 능선
   int terrainArea2 = rmCreateArea("west hills");
   rmSetAreaLocation(terrainArea2, 0.180, 0.520);
   rmSetAreaSize(terrainArea2, 0.0100, 0.0156);
   rmSetAreaTerrainType(terrainArea2, "GrassDirt25");
   rmSetAreaBaseHeight(terrainArea2, 3.0);
   rmSetAreaCoherence(terrainArea2, 0.65);

   // east hills: 동쪽 능선
   int terrainArea3 = rmCreateArea("east hills");
   rmSetAreaLocation(terrainArea3, 0.820, 0.480);
   rmSetAreaSize(terrainArea3, 0.0100, 0.0156);
   rmSetAreaTerrainType(terrainArea3, "GrassDirt25");
   rmSetAreaBaseHeight(terrainArea3, 3.0);
   rmSetAreaCoherence(terrainArea3, 0.65);

   // north defensive highland: 북쪽 방어형 고지대
   int terrainArea4 = rmCreateArea("north defensive highland");
   rmSetAreaLocation(terrainArea4, 0.500, 0.180);
   rmSetAreaSize(terrainArea4, 0.0324, 0.0506);
   rmSetAreaTerrainType(terrainArea4, "GrassDirt25");
   rmSetAreaBaseHeight(terrainArea4, 3.0);
   rmSetAreaCoherence(terrainArea4, 0.65);

   // north pond: 북쪽 작은 물
   int waterArea1 = rmCreateArea("north pond");
   rmSetAreaLocation(waterArea1, 0.500, 0.080);
   rmSetAreaSize(waterArea1, 0.0049, 0.0077);
   rmSetAreaTerrainType(waterArea1, "Greek River");
   rmSetAreaWaterType(waterArea1, "Greek River");
   rmSetAreaCoherence(waterArea1, 0.65);

   // south pond: 남쪽 작은 물
   int waterArea2 = rmCreateArea("south pond");
   rmSetAreaLocation(waterArea2, 0.500, 0.920);
   rmSetAreaSize(waterArea2, 0.0049, 0.0077);
   rmSetAreaTerrainType(waterArea2, "Greek River");
   rmSetAreaWaterType(waterArea2, "Greek River");
   rmSetAreaCoherence(waterArea2, 0.65);

   // central river: 중앙 세로 강
   int waterArea3 = rmCreateArea("central river");
   rmSetAreaLocation(waterArea3, 0.500, 0.500);
   rmSetAreaSize(waterArea3, 0.0049, 0.0077);
   rmSetAreaTerrainType(waterArea3, "Greek River");
   rmSetAreaWaterType(waterArea3, "Greek River");
   rmSetAreaCoherence(waterArea3, 0.65);

   // p1 back forest: 1번 후방 숲
   int forestArea1 = rmCreateArea("p1 back forest");
   rmSetAreaLocation(forestArea1, 0.140, 0.500);
   rmSetAreaSize(forestArea1, 0.0064, 0.0100);
   rmSetAreaForestType(forestArea1, "oak forest");
   rmSetAreaCoherence(forestArea1, 0.65);

   // p2 back forest: 2번 후방 숲
   int forestArea2 = rmCreateArea("p2 back forest");
   rmSetAreaLocation(forestArea2, 0.860, 0.500);
   rmSetAreaSize(forestArea2, 0.0064, 0.0100);
   rmSetAreaForestType(forestArea2, "oak forest");
   rmSetAreaCoherence(forestArea2, 0.65);

   // northwest forest: 북서 숲
   int forestArea3 = rmCreateArea("northwest forest");
   rmSetAreaLocation(forestArea3, 0.280, 0.220);
   rmSetAreaSize(forestArea3, 0.0081, 0.0127);
   rmSetAreaForestType(forestArea3, "oak forest");
   rmSetAreaCoherence(forestArea3, 0.65);

   // southeast forest: 남동 숲
   int forestArea4 = rmCreateArea("southeast forest");
   rmSetAreaLocation(forestArea4, 0.720, 0.780);
   rmSetAreaSize(forestArea4, 0.0081, 0.0127);
   rmSetAreaForestType(forestArea4, "oak forest");
   rmSetAreaCoherence(forestArea4, 0.65);

   // north cover forest: 북쪽 방어 숲
   int forestArea5 = rmCreateArea("north cover forest");
   rmSetAreaLocation(forestArea5, 0.500, 0.130);
   rmSetAreaSize(forestArea5, 0.0169, 0.0264);
   rmSetAreaForestType(forestArea5, "oak forest");
   rmSetAreaCoherence(forestArea5, 0.65);

   // middle north pass: 중앙 북쪽 통로
   int chokepointArea1 = rmCreateArea("middle north pass");
   rmSetAreaLocation(chokepointArea1, 0.500, 0.380);
   rmSetAreaSize(chokepointArea1, 0.0025, 0.0039);
   rmSetAreaTerrainType(chokepointArea1, "RoadA");
   rmSetAreaCoherence(chokepointArea1, 0.65);

   // middle south pass: 중앙 남쪽 통로
   int chokepointArea2 = rmCreateArea("middle south pass");
   rmSetAreaLocation(chokepointArea2, 0.500, 0.620);
   rmSetAreaSize(chokepointArea2, 0.0025, 0.0039);
   rmSetAreaTerrainType(chokepointArea2, "RoadA");
   rmSetAreaCoherence(chokepointArea2, 0.65);

   // central contest area: 중앙 교전 구역
   int chokepointArea3 = rmCreateArea("central contest area");
   rmSetAreaLocation(chokepointArea3, 0.500, 0.500);
   rmSetAreaSize(chokepointArea3, 0.0081, 0.0127);
   rmSetAreaTerrainType(chokepointArea3, "RoadA");
   rmSetAreaCoherence(chokepointArea3, 0.65);

   // north ford: 북쪽 강 건널목
   int chokepointArea4 = rmCreateArea("north ford");
   rmSetAreaLocation(chokepointArea4, 0.500, 0.320);
   rmSetAreaSize(chokepointArea4, 0.0016, 0.0025);
   rmSetAreaTerrainType(chokepointArea4, "RoadA");
   rmSetAreaCoherence(chokepointArea4, 0.65);

   // south ford: 남쪽 강 건널목
   int chokepointArea5 = rmCreateArea("south ford");
   rmSetAreaLocation(chokepointArea5, 0.500, 0.680);
   rmSetAreaSize(chokepointArea5, 0.0016, 0.0025);
   rmSetAreaTerrainType(chokepointArea5, "RoadA");
   rmSetAreaCoherence(chokepointArea5, 0.65);

   rmBuildAllAreas();

   // Starting town objects. Names can be changed in templates/aom_objects.txt.
   int startingSettlementDef = rmCreateObjectDef("starting settlement");
   rmAddObjectDefItem(startingSettlementDef, "Settlement Level 1", 1, 0.0);
   int startingTowerDef = rmCreateObjectDef("starting tower");
   rmAddObjectDefItem(startingTowerDef, "tower", 1, 0.0);
   int startingFoodDef = rmCreateObjectDef("starting food");
   rmAddObjectDefItem(startingFoodDef, "chicken", 6, 4.0);
   int i = 0;
   for (i = 1; i <= numPlayers) {
      rmPlaceObjectDefAtLoc(startingSettlementDef, i, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));
      rmPlaceObjectDefAtLoc(startingTowerDef, i, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));
      rmPlaceObjectDefAtLoc(startingFoodDef, 0, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));
   }

   // p1 safe gold: 시작 안전 금광
   int gold_mineDef1 = rmCreateObjectDef("Gold mine 1");
   rmAddObjectDefItem(gold_mineDef1, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef1, 0, 0.130, 0.570);

   // p1 forward gold: 전진 확장 금광
   int gold_mineDef2 = rmCreateObjectDef("Gold mine 2");
   rmAddObjectDefItem(gold_mineDef2, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef2, 0, 0.020, 0.420);

   // p2 safe gold: 시작 안전 금광
   int gold_mineDef3 = rmCreateObjectDef("Gold mine 3");
   rmAddObjectDefItem(gold_mineDef3, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef3, 0, 0.870, 0.570);

   // p2 forward gold: 전진 확장 금광
   int gold_mineDef4 = rmCreateObjectDef("Gold mine 4");
   rmAddObjectDefItem(gold_mineDef4, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef4, 0, 0.980, 0.420);

   // central bonus gold mine: 중앙 위험 보상 금광
   int gold_mineDef5 = rmCreateObjectDef("Gold mine 5");
   rmAddObjectDefItem(gold_mineDef5, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef5, 0, 0.500, 0.500);

   // p1 hunt: 초반 사냥감
   int huntableDef1 = rmCreateObjectDef("Huntable 1");
   rmAddObjectDefItem(huntableDef1, "deer", 6, 2.0);
   rmPlaceObjectDefAtLoc(huntableDef1, 0, 0.150, 0.440);

   // p2 hunt: 초반 사냥감
   int huntableDef2 = rmCreateObjectDef("Huntable 2");
   rmAddObjectDefItem(huntableDef2, "deer", 6, 2.0);
   rmPlaceObjectDefAtLoc(huntableDef2, 0, 0.850, 0.440);

   // p1 settlement: 확장 정착지
   int settlementDef1 = rmCreateObjectDef("Settlement 1");
   rmAddObjectDefItem(settlementDef1, "Settlement", 1, 2.0);
   rmPlaceObjectDefAtLoc(settlementDef1, 0, 0.040, 0.600);

   // p2 settlement: 확장 정착지
   int settlementDef2 = rmCreateObjectDef("Settlement 2");
   rmAddObjectDefItem(settlementDef2, "Settlement", 1, 2.0);
   rmPlaceObjectDefAtLoc(settlementDef2, 0, 0.960, 0.600);

   // north relic: 북쪽 유물
   int relicDef1 = rmCreateObjectDef("Relic 1");
   rmAddObjectDefItem(relicDef1, "relic", 1, 2.0);
   rmPlaceObjectDefAtLoc(relicDef1, 0, 0.500, 0.260);

   // south relic: 남쪽 유물
   int relicDef2 = rmCreateObjectDef("Relic 2");
   rmAddObjectDefItem(relicDef2, "relic", 1, 2.0);
   rmPlaceObjectDefAtLoc(relicDef2, 0, 0.500, 0.740);


   rmSetStatusText("AoM MapForge: complete", 1.0);
}

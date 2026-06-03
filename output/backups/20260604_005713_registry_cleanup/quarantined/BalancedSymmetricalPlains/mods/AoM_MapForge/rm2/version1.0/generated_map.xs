// AoM MapForge가 생성한 랜덤맵 스크립트
// 대상 게임: Age of Mythology: Extended Edition
// 0~100 설계 좌표를 랜덤맵 좌표 비율로 변환합니다.
// 오브젝트명과 지형명은 templates/aom_objects.txt, templates/aom_terrains.txt에서 관리합니다.

void main(void)
{
   // 맵: custom_map
   int numPlayers = rmGetNumberPlayers();
   rmSetStatusText("AoM MapForge: 맵 생성 중", 0.01);
   int mapSize = 260;
   if (cNumberNonGaiaPlayers > 4) mapSize = 300;
   if (cNumberNonGaiaPlayers > 6) mapSize = 340;
   rmSetMapSize(mapSize, mapSize);
   rmTerrainInitialize("GrassA", 0.0);
   rmSetLightingSet("default");

   // 0~100 좌표 기반 고정 플레이어 시작 위치
   if (numPlayers >= 1) rmSetPlayerLocation(1, 0.200, 0.380);
   if (numPlayers >= 2) rmSetPlayerLocation(2, 0.800, 0.380);
   if (numPlayers >= 3) rmSetPlayerLocation(3, 0.200, 0.620);
   if (numPlayers >= 4) rmSetPlayerLocation(4, 0.800, 0.620);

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

   // pillow mountain: Pillow 색상 분석 영역
   int terrainArea5 = rmCreateArea("pillow mountain");
   rmSetAreaLocation(terrainArea5, 0.479, 0.481);
   rmSetAreaSize(terrainArea5, 0.0484, 0.0756);
   rmSetAreaTerrainType(terrainArea5, "GrassDirt25");
   rmSetAreaBaseHeight(terrainArea5, 3.0);
   rmSetAreaCoherence(terrainArea5, 0.65);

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

   // pillow water: Pillow 색상 분석 영역
   int waterArea3 = rmCreateArea("pillow water");
   rmSetAreaLocation(waterArea3, 0.479, 0.429);
   rmSetAreaSize(waterArea3, 0.0484, 0.0756);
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

   // pillow forest: Pillow 색상 분석 영역
   int forestArea6 = rmCreateArea("pillow forest");
   rmSetAreaLocation(forestArea6, 0.547, 0.493);
   rmSetAreaSize(forestArea6, 0.0292, 0.0456);
   rmSetAreaForestType(forestArea6, "oak forest");
   rmSetAreaCoherence(forestArea6, 0.65);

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

   // pillow road: Pillow 색상 분석 영역
   int chokepointArea4 = rmCreateArea("pillow road");
   rmSetAreaLocation(chokepointArea4, 0.468, 0.447);
   rmSetAreaSize(chokepointArea4, 0.0255, 0.0398);
   rmSetAreaTerrainType(chokepointArea4, "GrassA");
   rmSetAreaCoherence(chokepointArea4, 0.65);

   rmBuildAllAreas();

   // 시작 정착지와 기본 자원입니다. 이름은 templates/aom_objects.txt에서 수정할 수 있습니다.
   int startingSettlementDef = rmCreateObjectDef("starting settlement");
   rmAddObjectDefItem(startingSettlementDef, "Settlement Level 1", 1, 0.0);
   int startingTowerDef = rmCreateObjectDef("starting tower");
   rmAddObjectDefItem(startingTowerDef, "tower", 1, 0.0);
   int startingFoodDef = rmCreateObjectDef("starting food");
   rmAddObjectDefItem(startingFoodDef, "chicken", 6, 4.0);
   int i = 0;
   for (i = 1; i <= numPlayers; i++) {
      rmPlaceObjectDefAtLoc(startingSettlementDef, i, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));
      rmPlaceObjectDefAtLoc(startingTowerDef, i, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));
      rmPlaceObjectDefAtLoc(startingFoodDef, 0, rmGetPlayerLocationX(i), rmGetPlayerLocationZ(i));
   }

   // p1 safe gold: 시작 안전 금광
   int gold_mineDef1 = rmCreateObjectDef("Gold mine 1");
   rmAddObjectDefItem(gold_mineDef1, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef1, 0, 0.130, 0.420);

   // p1 forward gold: 전진 확장 금광
   int gold_mineDef2 = rmCreateObjectDef("Gold mine 2");
   rmAddObjectDefItem(gold_mineDef2, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef2, 0, 0.020, 0.270);

   // p2 safe gold: 시작 안전 금광
   int gold_mineDef3 = rmCreateObjectDef("Gold mine 3");
   rmAddObjectDefItem(gold_mineDef3, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef3, 0, 0.870, 0.720);

   // p2 forward gold: 전진 확장 금광
   int gold_mineDef4 = rmCreateObjectDef("Gold mine 4");
   rmAddObjectDefItem(gold_mineDef4, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef4, 0, 0.980, 0.570);

   // p3 safe gold: 시작 안전 금광
   int gold_mineDef5 = rmCreateObjectDef("Gold mine 5");
   rmAddObjectDefItem(gold_mineDef5, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef5, 0, 0.130, 0.720);

   // p3 forward gold: 전진 확장 금광
   int gold_mineDef6 = rmCreateObjectDef("Gold mine 6");
   rmAddObjectDefItem(gold_mineDef6, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef6, 0, 0.020, 0.570);

   // p4 safe gold: 시작 안전 금광
   int gold_mineDef7 = rmCreateObjectDef("Gold mine 7");
   rmAddObjectDefItem(gold_mineDef7, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef7, 0, 0.870, 0.420);

   // p4 forward gold: 전진 확장 금광
   int gold_mineDef8 = rmCreateObjectDef("Gold mine 8");
   rmAddObjectDefItem(gold_mineDef8, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef8, 0, 0.980, 0.270);

   // central bonus gold mine: 중앙 위험 보상 금광
   int gold_mineDef9 = rmCreateObjectDef("Gold mine 9");
   rmAddObjectDefItem(gold_mineDef9, "Gold mine", 1, 2.0);
   rmPlaceObjectDefAtLoc(gold_mineDef9, 0, 0.500, 0.500);

   // p1 hunt: 초반 사냥감
   int huntableDef1 = rmCreateObjectDef("Huntable 1");
   rmAddObjectDefItem(huntableDef1, "deer", 6, 2.0);
   rmPlaceObjectDefAtLoc(huntableDef1, 0, 0.150, 0.290);

   // p2 hunt: 초반 사냥감
   int huntableDef2 = rmCreateObjectDef("Huntable 2");
   rmAddObjectDefItem(huntableDef2, "deer", 6, 2.0);
   rmPlaceObjectDefAtLoc(huntableDef2, 0, 0.850, 0.590);

   // p3 hunt: 초반 사냥감
   int huntableDef3 = rmCreateObjectDef("Huntable 3");
   rmAddObjectDefItem(huntableDef3, "deer", 6, 2.0);
   rmPlaceObjectDefAtLoc(huntableDef3, 0, 0.150, 0.590);

   // p4 hunt: 초반 사냥감
   int huntableDef4 = rmCreateObjectDef("Huntable 4");
   rmAddObjectDefItem(huntableDef4, "deer", 6, 2.0);
   rmPlaceObjectDefAtLoc(huntableDef4, 0, 0.850, 0.290);

   // p1 settlement: 확장 정착지
   int settlementDef1 = rmCreateObjectDef("Settlement 1");
   rmAddObjectDefItem(settlementDef1, "Settlement", 1, 2.0);
   rmPlaceObjectDefAtLoc(settlementDef1, 0, 0.040, 0.450);

   // p2 settlement: 확장 정착지
   int settlementDef2 = rmCreateObjectDef("Settlement 2");
   rmAddObjectDefItem(settlementDef2, "Settlement", 1, 2.0);
   rmPlaceObjectDefAtLoc(settlementDef2, 0, 0.960, 0.750);

   // p3 settlement: 확장 정착지
   int settlementDef3 = rmCreateObjectDef("Settlement 3");
   rmAddObjectDefItem(settlementDef3, "Settlement", 1, 2.0);
   rmPlaceObjectDefAtLoc(settlementDef3, 0, 0.040, 0.750);

   // p4 settlement: 확장 정착지
   int settlementDef4 = rmCreateObjectDef("Settlement 4");
   rmAddObjectDefItem(settlementDef4, "Settlement", 1, 2.0);
   rmPlaceObjectDefAtLoc(settlementDef4, 0, 0.960, 0.450);

   // north relic: 북쪽 유물
   int relicDef1 = rmCreateObjectDef("Relic 1");
   rmAddObjectDefItem(relicDef1, "relic", 1, 2.0);
   rmPlaceObjectDefAtLoc(relicDef1, 0, 0.500, 0.260);

   // south relic: 남쪽 유물
   int relicDef2 = rmCreateObjectDef("Relic 2");
   rmAddObjectDefItem(relicDef2, "relic", 1, 2.0);
   rmPlaceObjectDefAtLoc(relicDef2, 0, 0.500, 0.740);


   rmSetStatusText("AoM MapForge: 맵 생성 완료", 1.0);
}

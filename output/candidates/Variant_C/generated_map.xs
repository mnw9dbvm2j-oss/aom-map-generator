void main(void)
{
   rmSetStatusText("", 0.01);
   rmSetMapSize(200, 200);
   rmTerrainInitialize("GrassA");

   if (cNumberNonGaiaPlayers >= 1) rmSetPlayerLocation(1, 0.240, 0.430);
   if (cNumberNonGaiaPlayers >= 2) rmSetPlayerLocation(2, 0.840, 0.430);

   int imageWaterArea1 = rmCreateArea("image water 1");
   rmSetAreaLocation(imageWaterArea1, 0.510, 0.062);
   rmSetAreaSize(imageWaterArea1, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea1, "Greek River");
   rmSetAreaCoherence(imageWaterArea1, 0.65);

   int imageWaterArea2 = rmCreateArea("image water 2");
   rmSetAreaLocation(imageWaterArea2, 0.510, 0.902);
   rmSetAreaSize(imageWaterArea2, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea2, "Greek River");
   rmSetAreaCoherence(imageWaterArea2, 0.65);

   int imageWaterArea3 = rmCreateArea("image water 3");
   rmSetAreaLocation(imageWaterArea3, 0.510, 0.182);
   rmSetAreaSize(imageWaterArea3, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea3, "Greek River");
   rmSetAreaCoherence(imageWaterArea3, 0.65);

   int structureTerrainArea1 = rmCreateArea("structure terrain 1");
   rmSetAreaLocation(structureTerrainArea1, 0.500, 0.500);
   rmSetAreaSize(structureTerrainArea1, 0.0800, 0.0800);
   rmSetAreaTerrainType(structureTerrainArea1, "GrassA");
   rmSetAreaCoherence(structureTerrainArea1, 0.70);

   int structureTerrainArea2 = rmCreateArea("structure terrain 2");
   rmSetAreaLocation(structureTerrainArea2, 0.180, 0.520);
   rmSetAreaSize(structureTerrainArea2, 0.0100, 0.0144);
   rmSetAreaTerrainType(structureTerrainArea2, "GrassDirt25");
   rmSetAreaCoherence(structureTerrainArea2, 0.70);

   int structureTerrainArea3 = rmCreateArea("structure terrain 3");
   rmSetAreaLocation(structureTerrainArea3, 0.820, 0.480);
   rmSetAreaSize(structureTerrainArea3, 0.0100, 0.0144);
   rmSetAreaTerrainType(structureTerrainArea3, "GrassDirt25");
   rmSetAreaCoherence(structureTerrainArea3, 0.70);

   int structurePassArea1 = rmCreateArea("structure pass 1");
   rmSetAreaLocation(structurePassArea1, 0.500, 0.380);
   rmSetAreaSize(structurePassArea1, 0.0025, 0.0046);
   rmSetAreaTerrainType(structurePassArea1, "RoadA");
   rmSetAreaCoherence(structurePassArea1, 0.85);

   int structurePassArea2 = rmCreateArea("structure pass 2");
   rmSetAreaLocation(structurePassArea2, 0.500, 0.620);
   rmSetAreaSize(structurePassArea2, 0.0025, 0.0046);
   rmSetAreaTerrainType(structurePassArea2, "RoadA");
   rmSetAreaCoherence(structurePassArea2, 0.85);

   int structurePassArea3 = rmCreateArea("structure pass 3");
   rmSetAreaLocation(structurePassArea3, 0.500, 0.500);
   rmSetAreaSize(structurePassArea3, 0.0025, 0.0046);
   rmSetAreaTerrainType(structurePassArea3, "RoadA");
   rmSetAreaCoherence(structurePassArea3, 0.85);

   int structurePassArea4 = rmCreateArea("structure pass 4");
   rmSetAreaLocation(structurePassArea4, 0.500, 0.500);
   rmSetAreaSize(structurePassArea4, 0.0064, 0.0117);
   rmSetAreaTerrainType(structurePassArea4, "RoadA");
   rmSetAreaCoherence(structurePassArea4, 0.85);

   int structurePassArea5 = rmCreateArea("structure pass 5");
   rmSetAreaLocation(structurePassArea5, 0.350, 0.500);
   rmSetAreaSize(structurePassArea5, 0.0025, 0.0046);
   rmSetAreaTerrainType(structurePassArea5, "RoadA");
   rmSetAreaCoherence(structurePassArea5, 0.85);

   int structurePassArea6 = rmCreateArea("structure pass 6");
   rmSetAreaLocation(structurePassArea6, 0.650, 0.500);
   rmSetAreaSize(structurePassArea6, 0.0025, 0.0046);
   rmSetAreaTerrainType(structurePassArea6, "RoadA");
   rmSetAreaCoherence(structurePassArea6, 0.85);

   int structurePassArea7 = rmCreateArea("structure pass 7");
   rmSetAreaLocation(structurePassArea7, 0.500, 0.500);
   rmSetAreaSize(structurePassArea7, 0.0036, 0.0066);
   rmSetAreaTerrainType(structurePassArea7, "RoadA");
   rmSetAreaCoherence(structurePassArea7, 0.85);

   rmBuildAllAreas();

   int startingSettlementID = rmCreateObjectDef("starting settlement");
   rmAddObjectDefItem(startingSettlementID, "Settlement Level 1", 1, 0.0);
   rmSetObjectDefMinDistance(startingSettlementID, 0.0);
   rmSetObjectDefMaxDistance(startingSettlementID, 0.0);
   rmPlaceObjectDefPerPlayer(startingSettlementID, true);

   int closeGoldID = rmCreateObjectDef("close gold");
   rmAddObjectDefItem(closeGoldID, "gold mine", 1, 1.0);
   rmSetObjectDefMinDistance(closeGoldID, 16.0);
   rmSetObjectDefMaxDistance(closeGoldID, 24.0);
   rmPlaceObjectDefPerPlayer(closeGoldID, true, 1);

   int closeTreeID = rmCreateObjectDef("close trees");
   rmAddObjectDefItem(closeTreeID, "oak tree", 1, 0.0);
   rmSetObjectDefMinDistance(closeTreeID, 8.0);
   rmSetObjectDefMaxDistance(closeTreeID, 16.0);
   rmPlaceObjectDefPerPlayer(closeTreeID, false, 6);

   int closeFoodID = rmCreateObjectDef("close food");
   rmAddObjectDefItem(closeFoodID, "goat", 2, 2.0);
   rmSetObjectDefMinDistance(closeFoodID, 10.0);
   rmSetObjectDefMaxDistance(closeFoodID, 18.0);
   rmPlaceObjectDefPerPlayer(closeFoodID, true, 1);

   int extraSettlementID = rmCreateObjectDef("extra settlement");
   rmAddObjectDefItem(extraSettlementID, "Settlement", 1, 0.0);
   rmSetObjectDefMinDistance(extraSettlementID, 32.0);
   rmSetObjectDefMaxDistance(extraSettlementID, 45.0);
   rmPlaceObjectDefPerPlayer(extraSettlementID, false, 1);

   int forestImageDef1 = rmCreateObjectDef("image forest 1");
   rmAddObjectDefItem(forestImageDef1, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef1, 0, 0.130, 0.482, 1);

   int forestImageDef2 = rmCreateObjectDef("image forest 2");
   rmAddObjectDefItem(forestImageDef2, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef2, 0, 0.850, 0.482, 1);

   int forestImageDef3 = rmCreateObjectDef("image forest 3");
   rmAddObjectDefItem(forestImageDef3, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef3, 0, 0.270, 0.203, 1);

   int forestImageDef4 = rmCreateObjectDef("image forest 4");
   rmAddObjectDefItem(forestImageDef4, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef4, 0, 0.710, 0.762, 1);

   int forestImageDef5 = rmCreateObjectDef("image forest 5");
   rmAddObjectDefItem(forestImageDef5, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef5, 0, 0.290, 0.282, 1);

   int goldImageDef1 = rmCreateObjectDef("image gold 1");
   rmAddObjectDefItem(goldImageDef1, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef1, 0, 0.150, 0.535, 1);

   int goldImageDef2 = rmCreateObjectDef("image gold 2");
   rmAddObjectDefItem(goldImageDef2, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef2, 0, 0.060, 0.385, 1);

   int goldImageDef3 = rmCreateObjectDef("image gold 3");
   rmAddObjectDefItem(goldImageDef3, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef3, 0, 0.890, 0.535, 1);

   int goldImageDef4 = rmCreateObjectDef("image gold 4");
   rmAddObjectDefItem(goldImageDef4, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef4, 0, 0.960, 0.385, 1);

   int goldImageDef5 = rmCreateObjectDef("image gold 5");
   rmAddObjectDefItem(goldImageDef5, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef5, 0, 0.520, 0.465, 1);

   int goldImageDef6 = rmCreateObjectDef("image gold 6");
   rmAddObjectDefItem(goldImageDef6, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef6, 0, 0.520, 0.490, 1);

   int foodImageDef1 = rmCreateObjectDef("image food 1");
   rmAddObjectDefItem(foodImageDef1, "goat", 6, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef1, 0, 0.134, 0.412, 1);

   int foodImageDef2 = rmCreateObjectDef("image food 2");
   rmAddObjectDefItem(foodImageDef2, "goat", 6, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef2, 0, 0.834, 0.412, 1);

   int foodImageDef3 = rmCreateObjectDef("image food 3");
   rmAddObjectDefItem(foodImageDef3, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef3, 0, 0.234, 0.422, 1);

   int settlementImageDef1 = rmCreateObjectDef("image settlement 1");
   rmAddObjectDefItem(settlementImageDef1, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef1, 0, 0.072, 0.621, 1);

   int settlementImageDef2 = rmCreateObjectDef("image settlement 2");
   rmAddObjectDefItem(settlementImageDef2, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef2, 0, 0.960, 0.621, 1);

   int settlementImageDef3 = rmCreateObjectDef("image settlement 3");
   rmAddObjectDefItem(settlementImageDef3, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef3, 0, 0.682, 0.571, 1);

   int settlementImageDef4 = rmCreateObjectDef("image settlement 4");
   rmAddObjectDefItem(settlementImageDef4, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef4, 0, 0.332, 0.621, 1);

   rmSetStatusText("", 1.0);
}

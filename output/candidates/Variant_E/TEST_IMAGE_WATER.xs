void main(void)
{
   rmSetStatusText("", 0.01);
   rmSetMapSize(200, 200);
   rmTerrainInitialize("GrassA");

   rmPlacePlayersCircular(0.35, 0.35, 0.0);

   int imageWaterArea1 = rmCreateArea("image water 1");
   rmSetAreaLocation(imageWaterArea1, 0.500, 0.080);
   rmSetAreaSize(imageWaterArea1, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea1, "Greek River");
   rmSetAreaCoherence(imageWaterArea1, 0.65);

   int imageWaterArea2 = rmCreateArea("image water 2");
   rmSetAreaLocation(imageWaterArea2, 0.500, 0.920);
   rmSetAreaSize(imageWaterArea2, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea2, "Greek River");
   rmSetAreaCoherence(imageWaterArea2, 0.65);

   int imageWaterArea3 = rmCreateArea("image water 3");
   rmSetAreaLocation(imageWaterArea3, 0.500, 0.200);
   rmSetAreaSize(imageWaterArea3, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea3, "Greek River");
   rmSetAreaCoherence(imageWaterArea3, 0.65);

   int imageWaterArea4 = rmCreateArea("image water 4");
   rmSetAreaLocation(imageWaterArea4, 0.500, 0.200);
   rmSetAreaSize(imageWaterArea4, 0.0036, 0.0056);
   rmSetAreaWaterType(imageWaterArea4, "Greek River");
   rmSetAreaCoherence(imageWaterArea4, 0.65);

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

   rmSetStatusText("", 1.0);
}

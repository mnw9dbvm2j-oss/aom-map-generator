void main(void)
{
   rmSetStatusText("", 0.01);
   rmSetMapSize(200, 200);
   rmTerrainInitialize("GrassA");

   rmPlacePlayersCircular(0.35, 0.35, 0.0);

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

   int goldImageDef1 = rmCreateObjectDef("image gold 1");
   rmAddObjectDefItem(goldImageDef1, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef1, 0, 0.130, 0.520, 1);

   int goldImageDef2 = rmCreateObjectDef("image gold 2");
   rmAddObjectDefItem(goldImageDef2, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef2, 0, 0.040, 0.370, 1);

   int goldImageDef3 = rmCreateObjectDef("image gold 3");
   rmAddObjectDefItem(goldImageDef3, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef3, 0, 0.870, 0.520, 1);

   int goldImageDef4 = rmCreateObjectDef("image gold 4");
   rmAddObjectDefItem(goldImageDef4, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef4, 0, 0.960, 0.370, 1);

   int goldImageDef5 = rmCreateObjectDef("image gold 5");
   rmAddObjectDefItem(goldImageDef5, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef5, 0, 0.500, 0.450, 1);

   int goldImageDef6 = rmCreateObjectDef("image gold 6");
   rmAddObjectDefItem(goldImageDef6, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef6, 0, 0.500, 0.475, 1);

   int goldImageDef7 = rmCreateObjectDef("image gold 7");
   rmAddObjectDefItem(goldImageDef7, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef7, 0, 0.500, 0.500, 1);

   rmSetStatusText("", 1.0);
}

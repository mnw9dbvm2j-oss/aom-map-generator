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

   int forestImageDef1 = rmCreateObjectDef("image forest 1");
   rmAddObjectDefItem(forestImageDef1, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef1, 0, 0.140, 0.500, 1);

   int forestImageDef2 = rmCreateObjectDef("image forest 2");
   rmAddObjectDefItem(forestImageDef2, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef2, 0, 0.860, 0.500, 1);

   int forestImageDef3 = rmCreateObjectDef("image forest 3");
   rmAddObjectDefItem(forestImageDef3, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef3, 0, 0.280, 0.220, 1);

   int forestImageDef4 = rmCreateObjectDef("image forest 4");
   rmAddObjectDefItem(forestImageDef4, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef4, 0, 0.720, 0.780, 1);

   int forestImageDef5 = rmCreateObjectDef("image forest 5");
   rmAddObjectDefItem(forestImageDef5, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef5, 0, 0.500, 0.130, 1);

   rmSetStatusText("", 1.0);
}

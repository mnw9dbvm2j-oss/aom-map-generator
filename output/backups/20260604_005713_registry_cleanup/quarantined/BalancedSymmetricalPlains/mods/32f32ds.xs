void main(void)
{
   rmSetStatusText("", 0.01);
   rmSetMapSize(200, 200);
   rmTerrainInitialize("GrassA");

   if (cNumberNonGaiaPlayers >= 1) rmSetPlayerLocation(1, 0.160, 0.520);
   if (cNumberNonGaiaPlayers >= 2) rmSetPlayerLocation(2, 0.760, 0.520);
   if (cNumberNonGaiaPlayers >= 3) rmSetPlayerLocation(3, 0.160, 0.670);
   if (cNumberNonGaiaPlayers >= 4) rmSetPlayerLocation(4, 0.760, 0.370);

   int imageWaterArea1 = rmCreateArea("image water 1");
   rmSetAreaLocation(imageWaterArea1, 0.490, 0.085);
   rmSetAreaSize(imageWaterArea1, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea1, "Greek River");
   rmSetAreaCoherence(imageWaterArea1, 0.65);

   int imageWaterArea2 = rmCreateArea("image water 2");
   rmSetAreaLocation(imageWaterArea2, 0.490, 0.925);
   rmSetAreaSize(imageWaterArea2, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea2, "Greek River");
   rmSetAreaCoherence(imageWaterArea2, 0.65);

   int imageWaterArea3 = rmCreateArea("image water 3");
   rmSetAreaLocation(imageWaterArea3, 0.490, 0.205);
   rmSetAreaSize(imageWaterArea3, 0.0049, 0.0077);
   rmSetAreaWaterType(imageWaterArea3, "Greek River");
   rmSetAreaCoherence(imageWaterArea3, 0.65);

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
   rmPlaceObjectDefAtLoc(forestImageDef1, 0, 0.150, 0.505, 1);

   int forestImageDef2 = rmCreateObjectDef("image forest 2");
   rmAddObjectDefItem(forestImageDef2, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef2, 0, 0.870, 0.505, 1);

   int forestImageDef3 = rmCreateObjectDef("image forest 3");
   rmAddObjectDefItem(forestImageDef3, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef3, 0, 0.290, 0.225, 1);

   int forestImageDef4 = rmCreateObjectDef("image forest 4");
   rmAddObjectDefItem(forestImageDef4, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef4, 0, 0.730, 0.785, 1);

   int forestImageDef5 = rmCreateObjectDef("image forest 5");
   rmAddObjectDefItem(forestImageDef5, "oak tree", 8, 4.0);
   rmPlaceObjectDefAtLoc(forestImageDef5, 0, 0.310, 0.305, 1);

   int goldImageDef1 = rmCreateObjectDef("image gold 1");
   rmAddObjectDefItem(goldImageDef1, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef1, 0, 0.110, 0.430, 1);

   int goldImageDef2 = rmCreateObjectDef("image gold 2");
   rmAddObjectDefItem(goldImageDef2, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef2, 0, 0.040, 0.280, 1);

   int goldImageDef3 = rmCreateObjectDef("image gold 3");
   rmAddObjectDefItem(goldImageDef3, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef3, 0, 0.850, 0.730, 1);

   int goldImageDef4 = rmCreateObjectDef("image gold 4");
   rmAddObjectDefItem(goldImageDef4, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef4, 0, 0.940, 0.580, 1);

   int goldImageDef5 = rmCreateObjectDef("image gold 5");
   rmAddObjectDefItem(goldImageDef5, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef5, 0, 0.110, 0.730, 1);

   int goldImageDef6 = rmCreateObjectDef("image gold 6");
   rmAddObjectDefItem(goldImageDef6, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef6, 0, 0.040, 0.580, 1);

   int goldImageDef7 = rmCreateObjectDef("image gold 7");
   rmAddObjectDefItem(goldImageDef7, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef7, 0, 0.850, 0.430, 1);

   int goldImageDef8 = rmCreateObjectDef("image gold 8");
   rmAddObjectDefItem(goldImageDef8, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef8, 0, 0.940, 0.280, 1);

   int goldImageDef9 = rmCreateObjectDef("image gold 9");
   rmAddObjectDefItem(goldImageDef9, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef9, 0, 0.480, 0.510, 1);

   int goldImageDef10 = rmCreateObjectDef("image gold 10");
   rmAddObjectDefItem(goldImageDef10, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(goldImageDef10, 0, 0.520, 0.550, 1);

   int foodImageDef1 = rmCreateObjectDef("image food 1");
   rmAddObjectDefItem(foodImageDef1, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef1, 0, 0.746, 0.228, 1);

   int foodImageDef2 = rmCreateObjectDef("image food 2");
   rmAddObjectDefItem(foodImageDef2, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef2, 0, 0.251, 0.748, 1);

   int foodImageDef3 = rmCreateObjectDef("image food 3");
   rmAddObjectDefItem(foodImageDef3, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef3, 0, 0.316, 0.240, 1);

   int foodImageDef4 = rmCreateObjectDef("image food 4");
   rmAddObjectDefItem(foodImageDef4, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef4, 0, 0.233, 0.457, 1);

   int foodImageDef5 = rmCreateObjectDef("image food 5");
   rmAddObjectDefItem(foodImageDef5, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef5, 0, 0.706, 0.443, 1);

   int foodImageDef6 = rmCreateObjectDef("image food 6");
   rmAddObjectDefItem(foodImageDef6, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef6, 0, 0.824, 0.918, 1);

   int foodImageDef7 = rmCreateObjectDef("image food 7");
   rmAddObjectDefItem(foodImageDef7, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef7, 0, 0.282, 0.628, 1);

   int foodImageDef8 = rmCreateObjectDef("image food 8");
   rmAddObjectDefItem(foodImageDef8, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef8, 0, 0.802, 0.488, 1);

   int foodImageDef9 = rmCreateObjectDef("image food 9");
   rmAddObjectDefItem(foodImageDef9, "goat", 2, 2.0);
   rmPlaceObjectDefAtLoc(foodImageDef9, 0, 0.306, 0.498, 1);

   int settlementImageDef1 = rmCreateObjectDef("image settlement 1");
   rmAddObjectDefItem(settlementImageDef1, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef1, 0, 0.040, 0.444, 1);

   int settlementImageDef2 = rmCreateObjectDef("image settlement 2");
   rmAddObjectDefItem(settlementImageDef2, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef2, 0, 0.928, 0.744, 1);

   int settlementImageDef3 = rmCreateObjectDef("image settlement 3");
   rmAddObjectDefItem(settlementImageDef3, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef3, 0, 0.040, 0.744, 1);

   int settlementImageDef4 = rmCreateObjectDef("image settlement 4");
   rmAddObjectDefItem(settlementImageDef4, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef4, 0, 0.928, 0.444, 1);

   int settlementImageDef5 = rmCreateObjectDef("image settlement 5");
   rmAddObjectDefItem(settlementImageDef5, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef5, 0, 0.618, 0.544, 1);

   rmSetStatusText("", 1.0);
}

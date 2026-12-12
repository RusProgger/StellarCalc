
#include <stdio.h>

#define LIGHT_SPEED 299792.458
#define HOURS_IN_YEAR 8760.0

int main(void)
{
    double distance_ly;
    double speed_kmh;
    double distance_km;
    double time_hours;
    double time_years;

    printf("=== SPACE TRAVEL CALCULATOR ===\n\n");

    printf("Enter distance (light years): ");
    scanf("%lf", &distance_ly);

    printf("Enter spacecraft speed (km/h): ");
    scanf("%lf", &speed_kmh);

    if (distance_ly < 0 || speed_kmh <= 0) {
        printf("Invalid input!\n");
        return 1;
    }

    distance_km = distance_ly
                  * LIGHT_SPEED
                  * 60.0 * 60.0
                  * HOURS_IN_YEAR;

    time_hours = distance_km / speed_kmh;
    time_years = time_hours / HOURS_IN_YEAR;

    printf("\nDistance: %.2f light years\n", distance_ly);
    printf("Speed: %.2f km/h\n", speed_kmh);

    printf("\nFlight time: %.2f years\n", time_years);

    return 0;
}

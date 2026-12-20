import React from "react";
import { StyleSheet, Text, View } from "react-native";

export type AlertLevel = "none" | "warning" | "danger";

export interface WeatherAlert {
  code: string;
  level: AlertLevel;
  message: string;
}

export interface WeatherAlertSummary {
  overall_level: AlertLevel;
  inspection_recommended: boolean;
  alerts: WeatherAlert[];
}

const LEVEL_COLORS: Record<AlertLevel, { background: string; text: string }> = {
  none: { background: "#ecfdf5", text: "#065f46" },
  warning: { background: "#fffbeb", text: "#92400e" },
  danger: { background: "#fef2f2", text: "#991b1b" },
};

export function WeatherAlertList({ summary }: { summary: WeatherAlertSummary }) {
  const headerColors = LEVEL_COLORS[summary.overall_level];
  const headerText = summary.inspection_recommended
    ? summary.alerts.length === 0
      ? "Good conditions for an inspection."
      : "Inspection possible with caution."
    : "Inspection not recommended.";

  return (
    <View testID="weather-alerts" style={styles.container}>
      <View style={[styles.banner, { backgroundColor: headerColors.background }]}>
        <Text style={[styles.bannerText, { color: headerColors.text }]}>
          {headerText}
        </Text>
      </View>
      {summary.alerts.map((alert) => {
        const colors = LEVEL_COLORS[alert.level];
        return (
          <View
            key={alert.code}
            style={[styles.alertRow, { backgroundColor: colors.background }]}
          >
            <Text style={[styles.alertLevel, { color: colors.text }]}>
              {alert.level.toUpperCase()}
            </Text>
            <Text style={[styles.alertMessage, { color: colors.text }]}>
              {alert.message}
            </Text>
          </View>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    gap: 6,
  },
  banner: {
    borderRadius: 8,
    padding: 10,
  },
  bannerText: {
    fontSize: 13,
    fontWeight: "700",
  },
  alertRow: {
    borderRadius: 8,
    padding: 8,
    flexDirection: "row",
    gap: 8,
  },
  alertLevel: {
    fontSize: 12,
    fontWeight: "700",
  },
  alertMessage: {
    flex: 1,
    fontSize: 12,
  },
});

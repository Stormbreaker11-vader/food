import React, { useEffect, useState } from 'react';
import { View, Text, Button, FlatList, StyleSheet, ActivityIndicator, Alert } from 'react-native';
import { restaurantService, reservationService } from '../services/api';

interface RestaurantDetailScreenProps {
  navigation: any;
  route: any;
}

interface Table {
  id: number;
  table_number: string;
  capacity: number;
  is_available: boolean;
}

interface AIInsight {
  id: number;
  insight_type: string;
  content: string;
  confidence_score: number;
}

export default function RestaurantDetailScreen({ navigation, route }: RestaurantDetailScreenProps) {
  const { restaurantId } = route.params;
  const [restaurant, setRestaurant] = useState<any>(null);
  const [tables, setTables] = useState<Table[]>([]);
  const [aiInsights, setAiInsights] = useState<AIInsight[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadRestaurantData();
  }, [restaurantId]);

  const loadRestaurantData = async () => {
    try {
      const [restaurantData, tablesData, insightsData] = await Promise.all([
        restaurantService.getById(restaurantId),
        restaurantService.getTables(restaurantId),
        restaurantService.getAIInsights(restaurantId),
      ]);
      setRestaurant(restaurantData);
      setTables(tablesData);
      setAiInsights(insightsData);
    } catch (error) {
      console.error('Failed to load restaurant data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleBookTable = async (tableId: number) => {
    try {
      const reservationDate = new Date().toISOString();
      await reservationService.create(tableId, reservationDate, 2, 'Quick booking');
      Alert.alert('Success', 'Table booked successfully!');
      navigation.navigate('MyReservations');
    } catch (error: any) {
      Alert.alert('Booking Failed', error.response?.data?.detail || 'Something went wrong');
    }
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  if (!restaurant) {
    return (
      <View style={styles.center}>
        <Text>Restaurant not found</Text>
      </View>
    );
  }

  return (
    <FlatList
      data={[]}
      ListHeaderComponent={
        <View style={styles.container}>
          <Text style={styles.name}>{restaurant.name}</Text>
          <Text style={styles.address}>{restaurant.address}</Text>
          {restaurant.description && (
            <Text style={styles.description}>{restaurant.description}</Text>
          )}
          <Text style={styles.rating}>⭐ {restaurant.rating.toFixed(1)}</Text>
          
          {aiInsights.length > 0 && (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>🤖 AI Insights</Text>
              {aiInsights.map((insight) => (
                <View key={insight.id} style={styles.insightCard}>
                  <Text style={styles.insightType}>{insight.insight_type}</Text>
                  <Text style={styles.insightContent}>{insight.content}</Text>
                  <Text style={styles.confidence}>
                    Confidence: {(insight.confidence_score * 100).toFixed(0)}%
                  </Text>
                </View>
              ))}
            </View>
          )}
          
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Available Tables</Text>
            {tables.filter((t) => t.is_available).map((table) => (
              <View key={table.id} style={styles.tableCard}>
                <Text>Table {table.table_number}</Text>
                <Text>Capacity: {table.capacity} people</Text>
                <Button
                  title="Book Now"
                  onPress={() => handleBookTable(table.id)}
                />
              </View>
            ))}
          </View>
          
          <Button
            title="View All Reservations"
            onPress={() => navigation.navigate('RestaurantReservations', { restaurantId })}
          />
        </View>
      }
      renderItem={null}
    />
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 20,
  },
  name: {
    fontSize: 28,
    fontWeight: 'bold',
  },
  address: {
    fontSize: 16,
    color: '#666',
    marginTop: 5,
  },
  description: {
    fontSize: 14,
    color: '#888',
    marginTop: 10,
    lineHeight: 20,
  },
  rating: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#FFD700',
    marginTop: 10,
  },
  section: {
    marginTop: 25,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 15,
  },
  insightCard: {
    backgroundColor: '#E3F2FD',
    padding: 15,
    borderRadius: 10,
    marginBottom: 10,
  },
  insightType: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1976D2',
  },
  insightContent: {
    fontSize: 14,
    marginTop: 5,
  },
  confidence: {
    fontSize: 12,
    color: '#666',
    marginTop: 5,
  },
  tableCard: {
    backgroundColor: '#f5f5f5',
    padding: 15,
    borderRadius: 10,
    marginBottom: 10,
  },
  center: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
});

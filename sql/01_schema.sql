-- Cabin Pressure: table for the clean responses. Empty cells (not-applicable ratings) load as NULL.
CREATE TABLE responses (
  id INT PRIMARY KEY, gender TEXT, age INT, customer_type TEXT, type_of_travel TEXT, class TEXT,
  flight_distance INT, departure_delay NUMERIC, arrival_delay NUMERIC,
  departure_and_arrival_time_convenience NUMERIC, ease_of_online_booking NUMERIC, check_in_service NUMERIC,
  online_boarding NUMERIC, gate_location NUMERIC, on_board_service NUMERIC, seat_comfort NUMERIC,
  leg_room_service NUMERIC, cleanliness NUMERIC, food_and_drink NUMERIC, in_flight_service NUMERIC,
  in_flight_wifi_service NUMERIC, in_flight_entertainment NUMERIC, baggage_handling NUMERIC,
  satisfaction TEXT, satisfied SMALLINT
);
\copy responses FROM 'outputs/clean_responses.csv' CSV HEADER;

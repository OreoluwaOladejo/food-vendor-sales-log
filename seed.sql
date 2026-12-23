INSERT INTO menu_items (name, category, price, stock) VALUES
('Jollof Rice', 'Main', 1500.0, 50),
('Fried Rice', 'Main', 1600.0, 40),
('Chicken', 'Protein', 2000.0, 30),
('Plantain', 'Side', 500.0, 60),
('Puff Puff', 'Snack', 300.0, 100),
('Chapman', 'Drink', 800.0, 40),
('Zobo', 'Drink', 400.0, 50),
('Meat Pie', 'Snack', 700.0, 35);

INSERT INTO sales (menu_item_id, quantity, unit_price, total, sale_date) VALUES
(1, 2, 1500.0, 3000.0, '2024-12-01'),
(2, 1, 1600.0, 1600.0, '2024-12-01'),
(3, 3, 2000.0, 6000.0, '2024-12-01'),
(5, 5, 300.0, 1500.0, '2024-12-01'),
(1, 1, 1500.0, 1500.0, '2024-12-02'),
(4, 4, 500.0, 2000.0, '2024-12-02'),
(6, 2, 800.0, 1600.0, '2024-12-02'),
(3, 1, 2000.0, 2000.0, '2024-12-02'),
(7, 3, 400.0, 1200.0, '2024-12-03'),
(8, 2, 700.0, 1400.0, '2024-12-03');

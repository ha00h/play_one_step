SET NAMES utf8mb4;
CREATE TABLE IF NOT EXISTS product(
  id VARCHAR(36) PRIMARY KEY, name VARCHAR(200), price INT, stock INT,
  players_min INT, players_max INT, play_time INT, weight DECIMAL(3,1),
  category VARCHAR(50), visible TINYINT DEFAULT 1, description TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS shop_order(
  id VARCHAR(36) PRIMARY KEY, customer_ref VARCHAR(100), total INT,
  status VARCHAR(30) DEFAULT 'paid', tracking_no VARCHAR(50),
  ordered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS order_item(
  id VARCHAR(36) PRIMARY KEY, order_id VARCHAR(36), product_id VARCHAR(36),
  qty INT, price INT);
CREATE TABLE IF NOT EXISTS policy(
  id VARCHAR(36) PRIMARY KEY, version INT, exchange_window_days INT,
  auto_refund_limit INT, coupon_max_amount INT);
INSERT INTO product VALUES
('p-descent','디센트 2판',99000,12,2,5,120,2.9,'모험',1,'던전 탐험 협력 게임',NOW()),
('p-gloom','글룸헤이븐',189000,5,1,4,120,3.9,'협력',1,'캠페인 협력 게임',NOW()),
('p-brass','브라스: 버밍엄',72000,8,2,4,120,3.9,'전략',1,'산업혁명 전략 게임',NOW()),
('p-ark','아크 노바',85000,0,1,4,120,3.8,'경영',1,'동물원 경영 게임',NOW()),
('p-cascadia','캐스캐디아',45000,20,1,4,30,1.9,'가족',1,'타일 배치 가족 게임',NOW())
ON DUPLICATE KEY UPDATE name=VALUES(name);
INSERT INTO policy VALUES ('policy-1',1,7,30000,10000)
ON DUPLICATE KEY UPDATE version=VALUES(version);

CREATE TABLE IF NOT EXISTS inquiry(
  id VARCHAR(36) PRIMARY KEY, customer_ref VARCHAR(100), title VARCHAR(200),
  body TEXT, status VARCHAR(30) DEFAULT 'open',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS member(
  id VARCHAR(36) PRIMARY KEY, name VARCHAR(100), email VARCHAR(200),
  grade VARCHAR(30) DEFAULT '일반', point INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
INSERT INTO member VALUES ('m-demo','데모 회원','demo@hanpan.shop','일반',1200,NOW())
ON DUPLICATE KEY UPDATE name=VALUES(name);

CREATE TABLE IF NOT EXISTS idempotency_key(
  k VARCHAR(100) PRIMARY KEY, result TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

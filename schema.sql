CREATE DATABASE IF NOT EXISTS campus_runner
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE campus_runner;

-- 本模块只通过用户 ID 关联统一用户模块，不重复维护用户信息。
CREATE TABLE IF NOT EXISTS custom_orders (
    id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    publisher_id BIGINT UNSIGNED NOT NULL,
    runner_id BIGINT UNSIGNED NULL,
    title VARCHAR(80) NOT NULL,
    description VARCHAR(1000) NOT NULL,
    pickup_address VARCHAR(255) NOT NULL,
    delivery_address VARCHAR(255) NOT NULL,
    contact_phone VARCHAR(30) NULL,
    reward DECIMAL(10, 2) NOT NULL,
    deadline DATETIME NOT NULL,
    status ENUM('pending', 'accepted', 'in_progress', 'completed', 'cancelled')
        NOT NULL DEFAULT 'pending',
    accepted_at DATETIME NULL,
    completed_at DATETIME NULL,
    cancelled_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_custom_orders_status_created (status, created_at),
    INDEX idx_custom_orders_publisher (publisher_id, created_at),
    INDEX idx_custom_orders_runner (runner_id, created_at),
    CONSTRAINT chk_custom_orders_reward CHECK (reward > 0)
) ENGINE=InnoDB;


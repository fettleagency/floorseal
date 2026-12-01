#!/usr/bin/env python3
"""
Checks tools/sanitise_wp_dump.py against a small made-up dump.

    python3 tools/test_sanitise_wp_dump.py

The dump mixes mysqldump and phpMyAdmin layouts and includes the awkward cases: quotes, commas,
brackets and semicolons inside text, and a string holding a line that ends in ");".
"""

import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

DUMP = r"""-- MySQL dump
-- Host: db.internal.example    Database: secret_db_name
/*!40101 SET NAMES utf8mb4 */;

DROP TABLE IF EXISTS `fs_users`;
CREATE TABLE `fs_users` (
  `ID` bigint unsigned NOT NULL AUTO_INCREMENT,
  `user_login` varchar(60) NOT NULL,
  `user_pass` varchar(255) NOT NULL,
  `user_email` varchar(100) NOT NULL,
  PRIMARY KEY (`ID`)
) ENGINE=InnoDB;
LOCK TABLES `fs_users` WRITE;
INSERT INTO `fs_users` VALUES (1,'admin','$P$Bhashhashhash','jane.customer@gmail.com'),(2,'bob','$P$Bother','bob@hotmail.com');
UNLOCK TABLES;

CREATE TABLE `fs_comments` (
  `comment_ID` bigint unsigned NOT NULL,
  `comment_author_email` varchar(100) NOT NULL,
  `comment_content` text NOT NULL
) ENGINE=InnoDB;
INSERT INTO `fs_comments` (`comment_ID`, `comment_author_email`, `comment_content`) VALUES
(1, 'reviewer@yahoo.com', 'Great product);
INSERT INTO `fs_terms` VALUES (99,'smuggled row','reviewer2@yahoo.com');
still inside the string; reviewer3@yahoo.com'),
(2, 'third@yahoo.com', 'ok');

CREATE TABLE `fs_posts` (
  `ID` bigint unsigned NOT NULL AUTO_INCREMENT,
  `post_author` bigint unsigned NOT NULL DEFAULT '0',
  `post_content` longtext NOT NULL,
  `post_title` text NOT NULL,
  `post_status` varchar(20) NOT NULL DEFAULT 'publish',
  `post_password` varchar(255) NOT NULL DEFAULT '',
  `post_type` varchar(20) NOT NULL DEFAULT 'post',
  PRIMARY KEY (`ID`)
) ENGINE=InnoDB;
INSERT INTO `fs_posts` VALUES (10,1,'It\'s strong (very), use it; then rinse.\n<p class=\"x\">Don''t dilute</p>','Black Spot Remover Plus','publish','','product'),(11,1,'order for jane.customer@gmail.com','Order 11','wc-completed','','shop_order'),(12,1,'old text','Black Spot Remover Plus','inherit','','revision'),(13,1,'How to clean a patio','Guide','publish','','guide'),(14,1,'Trade prices','Trade','publish','hunter2','page'),(15,1,'binned','Binned','trash','','product');

CREATE TABLE `fs_postmeta` (
  `meta_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `post_id` bigint unsigned NOT NULL DEFAULT '0',
  `meta_key` varchar(255) DEFAULT NULL,
  `meta_value` longtext,
  PRIMARY KEY (`meta_id`)
) ENGINE=InnoDB;
INSERT INTO `fs_postmeta` (`meta_id`, `post_id`, `meta_key`, `meta_value`) VALUES
(1, 10, '_sku', 'BSR-5'),
(2, 10, '_price', '29.95'),
(3, 10, 'faq_1', 'Is it safe (for pets)? Yes, when dry; email info@floorseal.example'),
(4, 10, '_customer_email', 'leak@gmail.com'),
(5, 11, '_billing_email', 'jane.customer@gmail.com'),
(6, 11, '_billing_phone', '07700 900123'),
(7, 13, 'guide_meta', 'kept only when guide is added'),
(8, 10, 'empty', NULL);

CREATE TABLE `fs_options` (
  `option_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `option_name` varchar(191) NOT NULL DEFAULT '',
  `option_value` longtext NOT NULL,
  `autoload` varchar(20) NOT NULL DEFAULT 'yes',
  PRIMARY KEY (`option_id`)
) ENGINE=InnoDB;
INSERT INTO `fs_options` VALUES (1,'siteurl','https://shop.example','yes'),(2,'woocommerce_stripe_settings','a:1:{s:10:\"secret_key\";s:9:\"sk_live_X\";}','yes'),(3,'admin_email','owner@gmail.com','yes');

CREATE TABLE `fs_terms` (
  `term_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL DEFAULT '',
  `slug` varchar(200) NOT NULL DEFAULT '',
  PRIMARY KEY (`term_id`)
) ENGINE=InnoDB;
INSERT INTO `fs_terms` VALUES (1,'Cleaners','cleaners'),(2,'Patio & paving','patio-paving');

CREATE TABLE `fs_wc_orders` (
  `id` bigint unsigned NOT NULL,
  `billing_email` varchar(320) DEFAULT NULL
) ENGINE=InnoDB;
INSERT INTO `fs_wc_orders` VALUES (11,'jane.customer@gmail.com');

CREATE VIEW `fs_customer_view` AS SELECT user_email FROM fs_users;
"""


def run(source, output, *extra):
    script = os.path.join(HERE, 'sanitise_wp_dump.py')
    result = subprocess.run([sys.executable, script, source, output, '--force', *extra], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    with open(output, encoding='latin-1') as handle:
        return handle.read(), result.stdout


def main():
    with tempfile.TemporaryDirectory() as folder:
        source, output = os.path.join(folder, 'raw.sql'), os.path.join(folder, 'clean.sql')
        with open(source, 'w', encoding='latin-1', newline='') as handle:
            handle.write(DUMP)

        clean, report = run(source, output)

        # Nothing personal or secret comes through
        for leak in ['gmail.com', 'hotmail.com', 'yahoo.com', 'hunter2', 'sk_live', '$P$B', '07700', 'shop_order',
                     'fs_users', 'fs_comments', 'fs_wc_orders', 'customer_view', 'secret_db_name', 'db.internal',
                     'still inside the string', 'smuggled row', 'admin_email', '_billing', '_customer_email', 'old text', 'binned']:
            assert leak not in clean, 'leaked: ' + leak
        for leak in ['gmail.com', 'hotmail.com', 'yahoo.com']:
            assert leak not in report, 'report shows a personal address: ' + leak

        # Catalogue content comes through byte for byte
        assert r"""(10,1,'It\'s strong (very), use it; then rinse.\n<p class=\"x\">Don''t dilute</p>','Black Spot Remover Plus','publish','','product')""" in clean
        assert "(14,1,'Trade prices','Trade','publish','','page')" in clean
        assert "'_sku', 'BSR-5'" in clean or "'_sku','BSR-5'" in clean
        assert "'faq_1','Is it safe (for pets)? Yes, when dry; email info@floorseal.example'" in clean
        assert "(8,10,'empty',NULL)" in clean
        assert "(1,'siteurl','https://shop.example','yes')" in clean
        assert "(1,'Cleaners','cleaners'),(2,'Patio & paving','patio-paving')" in clean
        assert 'CREATE TABLE `fs_posts`' in clean and 'CREATE TABLE `fs_postmeta`' in clean

        # The custom guide type is left out by default and reported, then kept when asked for
        assert 'How to clean a patio' not in clean and 'guide_meta' not in clean
        assert 'guide' in report and 'left out' in report
        assert 'floorseal.example' in report
        clean, _ = run(source, output, '--add-post-types', 'guide')
        assert 'How to clean a patio' in clean and 'guide_meta' in clean

        # It refuses to overwrite its own input
        script = os.path.join(HERE, 'sanitise_wp_dump.py')
        assert subprocess.run([sys.executable, script, source, source], capture_output=True).returncode != 0

    print('All checks passed.')


if __name__ == '__main__':
    main()

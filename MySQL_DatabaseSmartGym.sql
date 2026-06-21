-- MySQL dump 10.13  Distrib 8.0.36, for Win64 (x86_64)
--
-- Host: localhost    Database: smart_gym_db
-- ------------------------------------------------------
-- Server version	8.0.37

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admin`
--

DROP TABLE IF EXISTS `admin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admin` (
  `admin_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password` varchar(100) NOT NULL,
  PRIMARY KEY (`admin_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admin`
--

LOCK TABLES `admin` WRITE;
/*!40000 ALTER TABLE `admin` DISABLE KEYS */;
INSERT INTO `admin` VALUES (1,'admin','admin123');
/*!40000 ALTER TABLE `admin` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `attendance`
--

DROP TABLE IF EXISTS `attendance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `attendance` (
  `attendance_id` int NOT NULL AUTO_INCREMENT,
  `member_id` int DEFAULT NULL,
  `attendance_date` date DEFAULT NULL,
  `status` varchar(10) DEFAULT NULL,
  PRIMARY KEY (`attendance_id`),
  KEY `member_id` (`member_id`),
  CONSTRAINT `attendance_ibfk_1` FOREIGN KEY (`member_id`) REFERENCES `members` (`member_id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `attendance`
--

LOCK TABLES `attendance` WRITE;
/*!40000 ALTER TABLE `attendance` DISABLE KEYS */;
INSERT INTO `attendance` VALUES (1,1,'2026-05-01','Present'),(2,2,'2026-05-01','Present'),(3,3,'2026-05-01','Absent'),(4,4,'2026-05-01','Present'),(5,5,'2026-05-01','Absent'),(6,1,'2026-05-02','Present'),(7,2,'2026-05-02','Absent'),(8,3,'2026-05-02','Present'),(9,6,'2026-05-02','Present'),(10,7,'2026-05-02','Present'),(11,8,'2026-05-03','Present'),(12,9,'2026-05-03','Present'),(14,4,'2026-05-31','Present');
/*!40000 ALTER TABLE `attendance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fitness_progress`
--

DROP TABLE IF EXISTS `fitness_progress`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `fitness_progress` (
  `progress_id` int NOT NULL AUTO_INCREMENT,
  `member_id` int DEFAULT NULL,
  `height` decimal(5,2) DEFAULT NULL,
  `weight` decimal(5,2) DEFAULT NULL,
  `bmi` decimal(5,2) DEFAULT NULL,
  `goal` varchar(50) DEFAULT NULL,
  `record_date` date DEFAULT NULL,
  PRIMARY KEY (`progress_id`),
  KEY `member_id` (`member_id`),
  CONSTRAINT `fitness_progress_ibfk_1` FOREIGN KEY (`member_id`) REFERENCES `members` (`member_id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fitness_progress`
--

LOCK TABLES `fitness_progress` WRITE;
/*!40000 ALTER TABLE `fitness_progress` DISABLE KEYS */;
INSERT INTO `fitness_progress` VALUES (1,1,1.75,72.00,23.51,'Muscle Gain','2026-05-01'),(2,2,1.62,68.00,25.91,'Weight Loss','2026-05-01'),(3,3,1.78,82.00,25.88,'General Fitness','2026-05-02'),(4,4,1.60,64.00,25.00,'Weight Loss','2026-05-02'),(5,5,1.72,90.00,30.42,'Muscle Gain','2026-05-03'),(6,6,1.65,58.00,21.30,'General Fitness','2026-05-03'),(7,7,1.80,70.00,21.60,'Muscle Gain','2026-05-04'),(8,8,1.58,72.00,28.84,'Weight Loss','2026-05-04'),(9,9,1.76,76.00,24.54,'General Fitness','2026-05-05');
/*!40000 ALTER TABLE `fitness_progress` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `members`
--

DROP TABLE IF EXISTS `members`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `members` (
  `member_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `age` int DEFAULT NULL,
  `gender` varchar(10) DEFAULT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `join_date` date DEFAULT NULL,
  `goal` varchar(50) DEFAULT NULL,
  `status` varchar(20) DEFAULT 'Active',
  `plan_id` int DEFAULT NULL,
  PRIMARY KEY (`member_id`),
  KEY `plan_id` (`plan_id`),
  CONSTRAINT `members_ibfk_1` FOREIGN KEY (`plan_id`) REFERENCES `membership_plans` (`plan_id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `members`
--

LOCK TABLES `members` WRITE;
/*!40000 ALTER TABLE `members` DISABLE KEYS */;
INSERT INTO `members` VALUES (1,'Aarav Singh',24,'Male','9000000001','aarav@example.com','2026-01-10','Muscle Gain','Active',2),(2,'Riya Gupta',28,'Female','9000000002','riya@example.com','2026-01-15','Weight Loss','Active',1),(3,'Karan Malhotra',31,'Male','9000000003','karan@example.com','2026-02-05','General Fitness','Active',3),(4,'Sneha Jain',26,'Female','9000000004','sneha@example.com','2026-02-12','Weight Loss','Active',2),(5,'Vikram Rao',35,'Male','9000000005','vikram@example.com','2026-03-01','Muscle Gain','Inactive',1),(6,'Pooja Arora',29,'Female','9000000006','pooja@example.com','2026-03-08','General Fitness','Active',4),(7,'Nitin Yadav',22,'Male','9000000007','nitin@example.com','2026-04-02','Muscle Gain','Active',1),(8,'Megha Soni',30,'Female','9000000008','megha@example.com','2026-04-10','Weight Loss','Active',3),(9,'Ankit Bansal',27,'Male','9000000009','ankit@example.com','2026-05-01','Weight Loss','Active',2),(11,'Simran Kaur',25,'Female','9000000010','simran@example.com','2026-05-15','Weight Loss','Active',1),(12,'Rajdeep Srivastava',26,'Male','8840546640','lalala@lalala','2026-05-31','Muscle Gain','Active',4);
/*!40000 ALTER TABLE `members` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `membership_plans`
--

DROP TABLE IF EXISTS `membership_plans`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `membership_plans` (
  `plan_id` int NOT NULL AUTO_INCREMENT,
  `plan_name` varchar(50) NOT NULL,
  `duration_months` int NOT NULL,
  `fees` decimal(10,2) NOT NULL,
  PRIMARY KEY (`plan_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `membership_plans`
--

LOCK TABLES `membership_plans` WRITE;
/*!40000 ALTER TABLE `membership_plans` DISABLE KEYS */;
INSERT INTO `membership_plans` VALUES (1,'Monthly',1,1500.00),(2,'Quarterly',3,4000.00),(3,'Half-Yearly',6,7500.00),(4,'Annual',12,14000.00);
/*!40000 ALTER TABLE `membership_plans` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments` (
  `payment_id` int NOT NULL AUTO_INCREMENT,
  `member_id` int DEFAULT NULL,
  `plan_id` int DEFAULT NULL,
  `amount` decimal(10,2) DEFAULT NULL,
  `payment_date` date DEFAULT NULL,
  `payment_status` varchar(20) DEFAULT NULL,
  `due_date` date DEFAULT NULL,
  PRIMARY KEY (`payment_id`),
  KEY `member_id` (`member_id`),
  KEY `plan_id` (`plan_id`),
  CONSTRAINT `payments_ibfk_1` FOREIGN KEY (`member_id`) REFERENCES `members` (`member_id`),
  CONSTRAINT `payments_ibfk_2` FOREIGN KEY (`plan_id`) REFERENCES `membership_plans` (`plan_id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

LOCK TABLES `payments` WRITE;
/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
INSERT INTO `payments` VALUES (1,1,2,4000.00,'2026-01-10','Paid',NULL),(2,2,1,1500.00,'2026-01-15','Paid',NULL),(3,3,3,7500.00,'2026-02-05','Paid',NULL),(4,4,2,4000.00,'2026-02-12','Paid',NULL),(5,5,1,1500.00,'2026-05-31','Paid',NULL),(6,6,4,14000.00,'2026-03-08','Paid',NULL),(7,7,1,1500.00,'2026-04-02','Paid',NULL),(8,8,3,7500.00,'2026-04-10','Paid',NULL),(9,9,2,4000.00,'2026-05-01','Paid',NULL);
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `trainers`
--

DROP TABLE IF EXISTS `trainers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `trainers` (
  `trainer_id` int NOT NULL AUTO_INCREMENT,
  `trainer_name` varchar(100) NOT NULL,
  `specialization` varchar(100) DEFAULT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `experience` int DEFAULT NULL,
  PRIMARY KEY (`trainer_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `trainers`
--

LOCK TABLES `trainers` WRITE;
/*!40000 ALTER TABLE `trainers` DISABLE KEYS */;
INSERT INTO `trainers` VALUES (1,'Rahul Sharma','Strength Training','9876543210',5),(2,'Priya Mehta','Weight Loss','9876543211',4),(3,'Amit Verma','CrossFit','9876543212',6),(4,'Neha Kapoor','Yoga and Flexibility','9876543213',3),(5,'Rajdeep Srivastava','Strength Training','9000583465',6);
/*!40000 ALTER TABLE `trainers` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-06-02  2:50:17

-- phpMyAdmin SQL Dump
-- version 5.2.0
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: Jul 16, 2025 at 05:20 AM
-- Server version: 8.0.30
-- PHP Version: 8.2.27

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_s_kasir`
--

-- --------------------------------------------------------

--
-- Table structure for table `tb_barang`
-- No 3

CREATE TABLE `tb_barang` (
  `id_barang` int NOT NULL,
  `kode_barang` varchar(20) NOT NULL,
  `nama_barang` varchar(100) NOT NULL,
  `satuan_barang` varchar(20) NOT NULL,
  `harga_barang` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `tb_barang`
-- No 7

INSERT INTO `tb_barang` (`id_barang`, `kode_barang`, `nama_barang`, `satuan_barang`, `harga_barang`) VALUES
(30, '9556126640121', 'Rexona Ap Deo Aero', 'Pcs', 12000),
(31, '9300830001743', 'Indomie Goreng', 'Bungkus', 3000),
(32, '8998899111223', 'Teh Botol Sosro', 'Botol', 5000),
(33, '8996001301000', 'Kopi ABC Sachet', 'Sachet', 2000),
(34, '8998888111122', 'Sabun Lifebuoy Merah', 'Batang', 4000),
(35, '8991002100123', 'Pepsodent Pasta Gigi', 'Tube', 8000),
(36, '8999999400011', 'Minyak Goreng Bimoli', 'Liter', 15000),
(37, '8996001600542', 'Susu Kental Manis Frisian Flag', 'Kaleng', 12000),
(38, '8998866601234', 'Shampoo Clear Men', 'Botol', 25000),
(39, '8992777720001', 'Mie Sedap Goreng', 'Bungkus', 3500),
(40, '8997005530012', 'Aqua Gelas', 'Dus', 5000),
(41, '8991122334455', 'Rinso Detergen Bubuk', 'Kg', 18000),
(42, '8998899001122', 'Chitato Rasa Ayam', 'Pack', 10000),
(43, '8996001444400', 'Biskuat Coklat', 'Pack', 5000),
(44, '8991234567890', 'Tissue Paseo', 'Roll', 7500);

-- --------------------------------------------------------

--
-- Table structure for table `tb_detail_penjualan`
-- No 6

CREATE TABLE `tb_detail_penjualan` (
  `id_detail_penjualan` int NOT NULL,
  `id_penjualan` int NOT NULL,
  `kode_barang` varchar(20) NOT NULL,
  `nama_barang` varchar(100) NOT NULL,
  `jumlah_barang` int NOT NULL,
  `satuan_barang` varchar(20) NOT NULL,
  `harga_barang` int NOT NULL,
  `total` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `tb_detail_penjualan`
--

INSERT INTO `tb_detail_penjualan` (`id_detail_penjualan`, `id_penjualan`, `kode_barang`, `nama_barang`, `jumlah_barang`, `satuan_barang`, `harga_barang`, `total`) VALUES
(21, 10, '8996001600542', 'Susu Kental Manis Frisian Flag', 1, 'Kaleng', 12000, 12000),
(22, 10, '8996001301000', 'Kopi ABC Sachet', 1, 'Sachet', 2000, 2000),
(23, 10, '9300830001743', 'Indomie Goreng', 1, 'Bungkus', 3000, 3000),
(24, 11, '8998888111122', 'Sabun Lifebuoy Merah', 1, 'Batang', 4000, 4000),
(25, 11, '9300830001743', 'Indomie Goreng', 1, 'Bungkus', 3000, 3000),
(26, 11, '8996001444400', 'Biskuat Coklat', 1, 'Pack', 5000, 5000),
(27, 12, '8997005530012', 'Aqua Gelas', 1, 'Dus', 5000, 5000),
(28, 12, '8998899001122', 'Chitato Rasa Ayam', 1, 'Pack', 10000, 10000),
(29, 12, '9300830001743', 'Indomie Goreng', 1, 'Bungkus', 3000, 3000),
(30, 12, '8992777720001', 'Mie Sedap Goreng', 1, 'Bungkus', 3500, 3500),
(31, 12, '8999999400011', 'Minyak Goreng Bimoli', 1, 'Liter', 15000, 15000),
(32, 13, '8996001600542', 'Susu Kental Manis Frisian Flag', 1, 'Kaleng', 12000, 12000),
(33, 13, '8998899001122', 'Chitato Rasa Ayam', 1, 'Pack', 10000, 10000),
(34, 13, '8997005530012', 'Aqua Gelas', 1, 'Dus', 5000, 5000),
(35, 13, '8991122334455', 'Rinso Detergen Bubuk', 1, 'Kg', 18000, 18000),
(36, 14, '8996001600542', 'Susu Kental Manis Frisian Flag', 1, 'Kaleng', 12000, 12000);

-- --------------------------------------------------------

--
-- Table structure for table `tb_pelanggan`
-- No 4

CREATE TABLE `tb_pelanggan` (
  `id_pelanggan` int NOT NULL,
  `nama_pelanggan` varchar(100) NOT NULL,
  `no_hp_pelanggan` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `tb_pelanggan`
--

INSERT INTO `tb_pelanggan` (`id_pelanggan`, `nama_pelanggan`, `no_hp_pelanggan`) VALUES
(1, 'Budi Santoso', '081234567890'),
(2, 'Ani Wijaya', '082345678901'),
(3, 'Citra Dewi', '083456789012'),
(4, 'Dodi Prasetyo', '084567890123'),
(5, 'Eka Putri', '085678901234');

-- --------------------------------------------------------

--
-- Table structure for table `tb_penjualan`
-- No 5

CREATE TABLE `tb_penjualan` (
  `id_penjualan` int NOT NULL,
  `tanggal_penjualan` datetime NOT NULL,
  `nama_pelanggan` varchar(100) NOT NULL,
  `nama_kasir` varchar(100) NOT NULL,
  `jenis_pembayaran` varchar(10) NOT NULL,
  `total_penjualan` int NOT NULL,
  `diskon` int NOT NULL,
  `bayar` int NOT NULL,
  `kembali` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- --------------------------------------------------------

--
-- Table structure for table `tb_users`
-- No 2

CREATE TABLE `tb_users` (
  `id_user` int NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(225) NOT NULL,
  `email` varchar(100) NOT NULL,
  `is_lock` enum('ACTIVE','NONACTIVE') NOT NULL DEFAULT 'ACTIVE',
  `login_attempts` int DEFAULT '0'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `tb_users`
--

INSERT INTO `tb_users` (`id_user`, `username`, `password`, `email`, `is_lock`, `login_attempts`) VALUES
(1, 'admin', '$2b$12$N9qo8uLOickgx2ZMRZoMy.Mrq8HjrB5JY4JjJ8v.EYvJ3JzJ8lJqO', 'admin@ipwua.ac.id', 'ACTIVE', 0),
(2, 'kasir1', '$2b$12$N9qo8uLOickgx2ZMRZoMy.Mrq8HjrB5JY4JjJ8v.EYvJ3JzJ8lJqO', 'kasir1@ipwua.ac.id', 'ACTIVE', 0),
(3, 'ika', '$2b$12$NEZuhOQzuB0eXrCoHALGR.BWfHgTMXoj9NUXVCQhVxs/W3OyqZaGK', 'ika@example.com', 'ACTIVE', 0),
(5, 'Aldi', '$2b$12$l122fPxqNagkcV32kBlRIuPrSBhkGPi3sC0sPqvBriMxa.Tbr2YMu', 'aldi@mail.com', 'ACTIVE', 0);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `tb_barang`
--
ALTER TABLE `tb_barang`
  ADD PRIMARY KEY (`id_barang`),
  ADD UNIQUE KEY `kode_barang` (`kode_barang`) USING BTREE;

--
-- Indexes for table `tb_detail_penjualan`
--
ALTER TABLE `tb_detail_penjualan`
  ADD PRIMARY KEY (`id_detail_penjualan`);

--
-- Indexes for table `tb_pelanggan`
--
ALTER TABLE `tb_pelanggan`
  ADD PRIMARY KEY (`id_pelanggan`),
  ADD UNIQUE KEY `no_hp_pelanggan` (`no_hp_pelanggan`);

--
-- Indexes for table `tb_penjualan`
--
ALTER TABLE `tb_penjualan`
  ADD PRIMARY KEY (`id_penjualan`);

--
-- Indexes for table `tb_users`
--
ALTER TABLE `tb_users`
  ADD PRIMARY KEY (`id_user`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `tb_barang`
--
ALTER TABLE `tb_barang`
  MODIFY `id_barang` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=45;

--
-- AUTO_INCREMENT for table `tb_detail_penjualan`
--
ALTER TABLE `tb_detail_penjualan`
  MODIFY `id_detail_penjualan` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=37;

--
-- AUTO_INCREMENT for table `tb_pelanggan`
--
ALTER TABLE `tb_pelanggan`
  MODIFY `id_pelanggan` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `tb_penjualan`
--
ALTER TABLE `tb_penjualan`
  MODIFY `id_penjualan` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT for table `tb_users`
--
ALTER TABLE `tb_users`
  MODIFY `id_user` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;

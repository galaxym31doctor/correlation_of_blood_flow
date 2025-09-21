import scipy as sp
import matplotlib as plt
import numpy as np

# Вводим и обрабатываем данные из файла

print("Укажите адрес файла для правой руки: ")
name_file = input()

data = []
with open(name_file, 'r') as file:
    for line in file:
        inner_list = [item.strip() for item in line.split('\t')]
        data.append(inner_list)
        
data_right_hand = []
time_start = float(data[0][1].replace(',', '.'))
for i in range (0, len(data)):
    temp = []
    temp.append(float(data[i][0].replace(',', '.')))
    temp.append(float(data[i][1].replace(',', '.')))
    data_right_hand.append(temp)

    data_right_hand[i][0] = data_right_hand[i][0] - 273.15
    data_right_hand[i][1] = data_right_hand[i][1] - time_start



print("Укажите адрес файла для левой руки: ")
name_file = input()
data = []
with open(name_file, 'r') as file:
    for line in file:
        inner_list = [item.strip() for item in line.split('\t')]
        data.append(inner_list)
        
data_left_hand = []
time_start = float(data[0][1].replace(',', '.'))
for i in range (0, len(data)):
    temp = []
    temp.append(float(data[i][0].replace(',', '.')))
    temp.append(float(data[i][1].replace(',', '.')))
    data_left_hand.append(temp)

    data_left_hand[i][0] = data_left_hand[i][0] - 273.15
    data_left_hand[i][1] = data_left_hand[i][1] - time_start



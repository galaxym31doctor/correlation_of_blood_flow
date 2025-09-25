import scipy as sp
from scipy.signal import butter, filtfilt
import matplotlib.pyplot as plt
import numpy as np
import sys
import pandas as pd
import os


def butter_highpass (cutoff, fs, order = 4):
    nyq = 0.5 * fs
    normal_cutoff  = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype = "low", analog = False)
    return b, a

def butter_lowpass (cutoff, fs, order = 4):
    nyq = 0.5 * fs
    normal_cutoff  = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype = "high", analog = False)
    return b, a
data_output = [ '_______________________________\n', f'|№| Вид кровотока | Кореляция |\n', '_______________________________\n']

print("Разместите файл с кодом в папку с уже пронумерованными и подготовленными файлами с данными из точек интереса, снятых с термограмм в формате L2, R2, L3, R3 и т.д. и запустите программу из этой папки Разместили? <Д/н>")
key = input()
if key == 'н':
    sys.exit()

# Вводим и обрабатываем данные из файла
# First to the right hand

for index in range(2, 6):
    name_file = "R" + str(index) + ".txt"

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


    # Second to the left hand
    name_file = name_file = "L" + str(index) + ".txt"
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



    
# After that, we need to make graphs and to save them

    data_right_hand_x = []
    data_right_hand_y = []
    
    for i in range (0, len(data_right_hand)):
        data_right_hand_x.append(data_right_hand[i][1])
        data_right_hand_y.append(data_right_hand[i][0])
    

    data_left_hand_x = []
    data_left_hand_y = []

    for i in range (0, len(data_right_hand)):
        data_left_hand_x.append(data_left_hand[i][1])
        data_left_hand_y.append(data_left_hand[i][0])
    

    df = pd.DataFrame(data_right_hand_y, columns = ['rightFinger'])
    df['leftFinger'] = data_left_hand_y



    #Теперь усредним график
    windows_size = 5
    window = np.ones(windows_size)/windows_size

    fs = 1 #Частота дискретизации
    cutoff = 0.15 # частота среза (Гц)
    b, a = butter_highpass(cutoff, fs, order = 4)
    df['completeRightFingerData'] = filtfilt(b, a, df['rightFinger'])

    #plt.subplot(2, 1, 1)
    #plt.plot(df['rightFinger'], label = "исходные данные", color = 'blue')
    #plt.plot(df['completeRightFingerData'], label = 'Вычет первого из второго', color = 'green')

    #Выполним преобразование Фурье
    df['completeRightFingerData'] = df['completeRightFingerData']
    df['completeRightFingerData'] = np.nan_to_num(df['completeRightFingerData'])
    result_fft = np.fft.fft(df['completeRightFingerData'], axis = -1)
    frequences = np.fft.fftfreq(len(df['completeRightFingerData']), 1/fs)
    positive_frequences = frequences[:len(frequences)//2]
    magnitude = np.abs(result_fft)[:len(result_fft)//2]

    #plt.subplot(2, 1, 2)
    #plt.plot(positive_frequences, magnitude, label = 'Спектр частот полученного сигнала (Преобразование Фурье)')   


    #Теперь усредним график
    b, a = butter_highpass(cutoff, fs, order = 4)
    df['completeLeftFingerData'] = filtfilt(b, a, df['leftFinger'])


    plt.subplot(2, 1, 1)
    plt.plot(df['leftFinger'], label = "исходные данные", color = 'orange')
    plt.plot(df['completeLeftFingerData'], label = 'Вычет первого из второго', color = 'red')

#Выполним преобразование Фурье
    df['completeLeftFingerData'] = df['completeLeftFingerData']
    df['completeLeftFingerData'] = np.nan_to_num(df['completeLeftFingerData'])
    result_fft = np.fft.fft(df['completeLeftFingerData'], axis = -1)
    frequences = np.fft.fftfreq(len(df['completeLeftFingerData']), 1/fs)
    positive_frequences = frequences[:len(frequences)//2]
    magnitude = np.abs(result_fft)[:len(result_fft)//2]

    #plt.subplot(2, 1, 2)
    #plt.plot(positive_frequences, magnitude, label = 'Спектр частот полученного сигнала (Преобразование Фурье)')
    #plt.show()
   
# Делаем вырезы из полученного сигнала
    cutoff = 0.07
    b, a = butter_highpass(cutoff, fs, order = 4)
    df['Rmiog'] = filtfilt(b, a, df['rightFinger'])
    
    cutoff = 0.15
    b, a = butter_lowpass(cutoff, fs, order = 4)
    df['Rmiog'] = filtfilt(b, a, df['Rmiog'])

    cutoff = 0.0095
    b, a = butter_highpass(cutoff, fs, order = 4)
    df['Rendot'] = filtfilt(b, a, df['rightFinger'])
    
    cutoff = 0.02
    b, a = butter_lowpass(cutoff, fs, order = 4)
    df['Rendot'] = filtfilt(b, a, df['Rendot'])

    coutoff = 0.046
    b, a = butter_highpass(cutoff, fs, order = 4)
    df['Rneuro'] = filtfilt(b, a, df['rightFinger'])
    
    cutoff = 0.02
    b, a = butter_lowpass(cutoff, fs, order = 4)
    df['Rneuro'] = filtfilt(b, a, df['Rneuro'])


    cutoff = 0.07
    b, a = butter_highpass(cutoff, fs, order = 4)
    df['Lmiog'] = filtfilt(b, a, df['leftFinger'])
    
    cutoff = 0.15
    b, a = butter_lowpass(cutoff, fs, order = 4)
    df['Lmiog'] = filtfilt(b, a, df['Lmiog'])

    cutoff = 0.0095
    b, a = butter_highpass(cutoff, fs, order = 4)
    df['Lendot'] = filtfilt(b, a, df['leftFinger'])
    
    cutoff = 0.02
    b, a = butter_lowpass(cutoff, fs, order = 4)
    df['Lendot'] = filtfilt(b, a, df['Lendot'])

    coutoff = 0.046
    b, a = butter_highpass(cutoff, fs, order = 4)
    df['Lneuro'] = filtfilt(b, a, df['leftFinger'])
    
    cutoff = 0.02
    b, a = butter_lowpass(cutoff, fs, order = 4)
    df['Lneuro'] = filtfilt(b, a, df['Lneuro'])

    plt.subplot (3, 1, 1)
    plt.plot(df['Lmiog'])    
    plt.plot(df['Rmiog'])
    
    plt.subplot (3, 1, 2)
    plt.plot(df['Rneuro'])
    plt.plot(df['Lneuro'])
    plt.subplot (3, 1, 3)
    plt.plot(df['Rendot'])
    plt.plot(df['Lendot'])

    corrMio = df['Rmiog'].corr(df['Lmiog'])
    corrEndo = df['Rendot'].corr(df['Lendot'])    
    corrNeuro = df['Rneuro'].corr(df['Lneuro'])
    print('Кореляция между этими контрлатеральными подушками пальцев для следующих видов кровотока составила: ')
    print(' 1) для миогенного кровотока: ', corrMio)
    print(' 2) для эндотелиального кровотока: ', corrEndo)
    print(' 3) для нейрогенного кровотока: ', corrNeuro)
    #if not os.path.exists('/Отчёт в графиках'):
        #os.makedirs('/Отчёт в графиках')
    plt.savefig(f'{index}.png')
    #plt.show()
    data_output.append(f'|{index}|   эндогенный   | {corrEndo} |\n')
    data_output.append('_______________________________\n')
    data_output.append(f'|{index}|   нейрогенный   | {corrNeuro} |\n')
    data_output.append('_______________________________\n')
    data_output.append(f'|{index}|   миогенный   | {corrMio} |\n')
    data_output.append('_______________________________\n')
                       
with open ("Отчёт.txt", 'w') as file:
    for i in range(0, len(data_output)):        
        file.writelines(data_output[i])
    file.close()
    
    




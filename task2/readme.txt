README.txt
Task2 Reliable UDP (GBN Protocol)

姓名：吕书宁  
学号：241002418

一、运行环境
操作系统：macOS Sequoia 15.7.
Python版本：Python 3.13
开发工具：VS Code
抓包工具：Wireshark 4.6.4
第三方库：pandas

二、文件说明
udpclient.py -> UDP客户端程序。
udpserver.py -> UDP服务器程序。
run_log.txt -> 客户端运行日志文件。
README.txt -> 运行说明文档。

三、程序功能
本程序基于UDP Socket实现可靠数据传输，并在应用层模拟TCP的可靠传输机制。
程序首先在UDP之上模拟连接建立过程。客户端启动后向服务器发送连接请求报文，其中包含经过异或运算处理后的StudentID。服务器收到请求后验证StudentID是否合法，验证成功后返回连接建立响应报文。
连接建立完成后，客户端采用Go-Back-N（GBN）协议进行可靠数据传输。客户端共发送30个UDP数据包，每个数据包数据部分固定80字节，发送窗口大小固定为5个数据包（共400字节）。
服务器采用累计确认（Cumulative ACK）机制确认数据包。当服务器模拟丢弃某个数据包时，客户端在超时后执行Go-Back-N重传，即从窗口基序号开始重传当前窗口中的所有未确认数据包。

程序能够统计：
1. 最大RTT（Round Trip Time）
2. 最小RTT
3. 平均RTT
4. RTT标准差
5. 丢包率
程序同时生成run_log.txt日志文件，并记录每次发包、收包、超时以及重传事件。

四、协议报文格式
1. Connection Request报文
Type（2 Bytes）
StudentID（2 Bytes）
其中：Type = 1
StudentID = 2418 XOR 0x5A3C = 0x0972 XOR ）x5A3C =21326

2. Connection Response报文
Type（2 Bytes）
其中：Type = 2

3. Data报文
Type（2 Bytes）
Seq（2 Bytes），表示数据包序号
Length（2 Bytes），表示数据长度
Payload（80 Bytes），表示数据内容
其中：Type = 3

4. ACK报文
Type（2 Bytes）
AckSeq（2 Bytes），表示累计确认序号
ServerTime（8 Bytes），表示服务器发送ACK时的系统时间戳
其中：Type = 4

五、程序运行方法
1. 打开终端进入项目目录
cd /Desktop/task2

2. 启动服务器
python3 udpserver.py
成功后显示：
UDP Server Start

3. 打开新的终端窗口启动客户端
python3 udpclient.py 127.0.0.1 9999
参数说明：127.0.0.1 为服务器IP地址，9999 为服务器端口号。

4. 客户端运行过程中将显示：
数据包发送信息
累计确认信息
RTT信息
超时信息
重传信息

例如：
第1个(第180字节)client端已经发送
第1个(第180字节)server端已经收到，RTT=0.14 ms，Server Time=13:41:59

5. 程序运行结束后生成
run_log.txt

6. Wireshark抓包
选择：
lo0 (Loopback)
过滤条件：
udp.port == 9999

六、GBN协议实现说明
发送窗口大小固定为5个数据包。
每个数据包80字节。
因此发送窗口大小为：5 × 80 = 400 Bytes
客户端允许连续发送窗口中的多个数据包。
服务器采用累计确认方式：ACK = n，表示服务器已经连续收到1n号数据包。
若某个数据包丢失，则客户端在300ms（0.3s）超时后执行Go-Back-N重传。

例如：
窗口内发送：
1 2 3 4 5
若3号包丢失，则服务器只能返回：
ACK = 2
客户端超时后重传：
3 4 5
以及窗口中后续未确认的数据包6 7。

七、日志与抓包验证
Connection Request报文
run_log：SEND ConnectionRequest
Wireshark：0001 534E
其中：0001表示Type=1，21326 = 0x534E，534E表示StudentID

Connection Response报文
Wireshark：0002
表示：Type=2

Data报文
run_log：SEND Seq=1
Wireshark：0003 + Seq + Length + Payload
其中：0003表示Type=3

ACK报文
run_log：ACK=1
Wireshark：0004 + AckSeq + ServerTime
其中：0004表示Type=4，AckSeq表示累计确认序号，ServerTime表示服务器时间戳。

八、统计结果说明
程序运行结束后输出如下统计信息：
Packets
Max RTT
Min RTT
Average RTT
Std RTT
Total Send
Retransmissions
Loss Rate

其中：
Loss Rate计算公式为：
Loss Rate = (1 - 30 / Total Send) × 100%

例如：
Total Send = 68
Loss Rate = (1 - 30 / 68) × 100% = 55.88%

Github link:
RadHamm/CPAN226_Lab2_StevenHamm

Explanation of buffer logic:
The buffer logic used was the logic/pseudocode given in the lab notes.  Essentially the server starts a database / dictionary of the received packets, initialized starting at 0, this stored information are the packets of data that are, out-of-order packets, while duplicates are ignored / discarded.  The packets are sent to the client in the correct order prefixed with the header attached to each packet.  So essentially if packets were received in the order of 1, 2, 3, 4, 3, 7, 8, 5, 6, the packets 1 2 3 4 would follow the correct sequence would immediately be sent, 3 is a duplicate so it would be ignored and discarded, 7 is not after 4, but it is not a duplicate, so it would sit in the buffer, same with 8, packet 5 then 6 are next, get sent immediately then the buffer realizes it contains the next packet in sequence containing 7 and 8 and then are sent to the client and the packets continue on this way until all are received and sent. This is how the server buffer works, it ensures all packets are correctly written and received in the correct order in order to reconstruct the original file.


Screenshot 1 – no relay
 
![alt text](image.png)





Screenshot 2 – corrupted image
 


![alt text](image-1.png)




Screenshot 3 – Modified code, original relay test
 


![alt text](image-2.png)







Screenshot 4: final check relay test
![alt text](image-3.png)



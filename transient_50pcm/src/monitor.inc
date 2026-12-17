c  Read accepted fluid state, using the same database as majout.for.
c  Reserved slots 20001..20006 do not overlap the 26 x 40 interface.
       zedr(20001:20006)=-1.d0
       gt_b=filndx(4)
       do gt_k=gt_b,gt_b+(nvols(2,gt_b)-1)*ivskp,ivskp
         if (volno(2,gt_k).eq.125010000) then
           zedr(20001)=tempg(gt_k)
           zedr(20003)=p(gt_k)
         else if (volno(2,gt_k).eq.114010000) then
           zedr(20002)=tempg(gt_k)
           zedr(20004)=p(gt_k)
         endif
       enddo
       gt_b=filndx(5)
       do gt_k=gt_b,gt_b+(njuns(2,gt_b)-1)*ijskp,ijskp
         if (junno(2,gt_k).eq.206000000) zedr(20005)=mflowj(gt_k)
         if (junno(2,gt_k).eq.203000000) zedr(20006)=mflowj(gt_k)
       enddo

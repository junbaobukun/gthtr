c  Heat structure input is skipped during a native restart. Reconstruct
c  the lengths from the restored database before using cumulative offsets.
       if (n.ne.0.or.zedi(2).ne.26) error stop 'Expected 26 GTHTR groups'
       gt_layers=.false.
       do gt_u=1,26
         if (ivtd(gt_u).ne.1000+gt_u) error stop 'Unexpected coupling group order'
       enddo
       gt_b=filndx(8)
       do gt_k=1,nhtstr(2,gt_b)
         gt_ptr=ihtptr(2,gt_b+gt_k-1)+gt_b
         gt_u=ia(2,gt_ptr)/1000-1000
         if (gt_u.ge.1.and.gt_u.le.26) then
           gt_v=mod(ia(2,gt_ptr),1000)
           if (gt_v.lt.1.or.gt_v.gt.40) error stop 'Invalid GTHTR layer'
           if (gt_layers(gt_v,gt_u)) error stop 'Repeated GTHTR layer'
           gt_layers(gt_v,gt_u)=.true.
         endif
       enddo
       if (.not.all(gt_layers)) error stop 'Incomplete restart heat structure mapping'
       do gt_u=1,26
         zedi(liq+lig*gt_u-1)=size(gt_layers,1)
       enddo

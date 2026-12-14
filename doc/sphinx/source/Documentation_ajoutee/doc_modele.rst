Modèle géométrique
==================

Notations : :math:`A_1=(0,0)`, :math:`A_5=(l_0,0)`, angles mesurés depuis :math:`\vec{x}_0`.
Les articulations :math:`A_1` et :math:`A_5` sont actives (:math:`q_1`, :math:`q_4`),
les autres sont passives (:math:`q_2`, :math:`q_3`).

Fermeture de boucle
-------------------

.. math::

   \begin{cases}
   l_1\cos q_1 + l_2\cos q_2 + l_3\cos q_3 - l_4\cos q_4 - l_0 = 0 \qquad (1)\\
   l_1\sin q_1 + l_2\sin q_2 + l_3\sin q_3 - l_4\sin q_4 = 0 \qquad (2)
   \end{cases}

Modèle géométrique direct (MGD)
-------------------------------

Connaissant :math:`(q_1,q_4)` :

.. math::

   A_2 = (l_1\cos q_1, \sin q_1),\qquad
   A_4 = (l_0 + l_4\cos q_4, l_4\sin q_4)

:math:`A_3` est à l'intersection des cercles de centres :math:`A_2`, :math:`A_4`
et de rayons :math:`l_2`, :math:`l_3`. Avec :math:`d=\|A_4-A_2\|`,
:math:`\vec u=(A_4-A_2)/d` et :math:`\vec n` le vecteur :math:`\vec u` tourné de 90° :

.. math::

   a=\frac{l_2^2-l_3^2+d^2}{2d},\qquad h=\sqrt{l_2^2-a^2},\qquad
   A_3 = A_2 + a\,\vec u + h\,\vec n

La solution existe si :math:`|l_2-l_3|\le d\le l_2+l_3`.

Modèle géométrique inverse (MGI)
--------------------------------

Connaissant :math:`A_3=(x,y)`, avec :math:`r_1=\|A_3-A_1\|` et :math:`r_4=\|A_3-A_5\|` :

.. math::

   q_1 = \operatorname{atan2}(y,x) + \arccos\frac{l_1^2+r_1^2-l_2^2}{2\,l_1\,r_1}

.. math::

   q_4 = \operatorname{atan2}(y,x-l_0) - \arccos\frac{l_4^2+r_4^2-l_3^2}{2\,l_4\,r_4}

Les signes :math:`+` et :math:`-` correspondent à la configuration du schéma.

Implémentation
--------------
Dans l'objectif de créer le code kinematics.py, on écrit dans un premier temps une 
fonction _intersection_cercles qui permet de détecter s'il y a une intersection et 
de renvoyer les coordonnées des points concernés si c'est le cas.
---
En se fondant sur cette fonction, on remplit la fonction forward_kinematics de la 
manière suivante : on détermine la position des poins A2 et A4 à l'aide des équations 
(1) et (2) du MGD, puis on étudie l'intersection des cercles de centres A2 et A4 et 
de rayons les longueurs des bras. On détermine ainsi les coordonnées de A3, puis on 
ajoute l'offset lié à la position du stylo en se fondant sur la CAO fournie. On 
obtient ainsi les coordonnées modélisées du stylo en fonction de q1 et q4.
---
De la même manière, pour la fonction inverse_kinematics, on part des coordonnées 
finales et on remonte par intersection des cercles de centres A1 et A3 d'un côté, 
A3 et A4 de l'autre. Les données q1 et q4 sont alors obtenues en utilisant atan2.



.. automodule:: five_bars_kinematics.kinematics
   :members:

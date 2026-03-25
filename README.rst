===============
chibi_container
===============


.. image:: https://img.shields.io/pypi/v/chibi_container.svg
        :target: https://pypi.python.org/pypi/chibi_container

.. image:: https://readthedocs.org/projects/chibi-container/badge/?version=latest
        :target: https://chibi-container.readthedocs.io/en/latest/?badge=latest
        :alt: Documentation Status


libreria para mantener y crear contenedores y servidores


*********
como usar
*********

Crear un liver que seria una maquina remota

.. code-block:: bash

	from chibi_container.liver import Liver


	class Server( Liver ):
		user = root
		host = locahost

	Server.status() # run ping and check ssh port
	Server.attach() # entrar a ssh interactivo


* Free software: WTFPL
* Documentation: https://chibi-container.readthedocs.io.


Features
--------

* TODO

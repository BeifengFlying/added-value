================
Embedding Images
================

Directive: image-ref – embed images
===================================

The standard ``image`` directive requires the location of the image to be written into the
document. The ``image-ref`` directive instead retrieves the location from a Python object, so that
code can report the locations of its own images.

The object, which must be provided as the only argument to the directive, can be any of the
following:

* A string, which is interpreted exactly as if it had been given to the ``image`` directive. It can
  be a path relative to the document, a path beginning with ``/``, which is relative to the root of
  the documentation source, or a URL.

* A relative ``pathlib.Path``, which is relative to the document.

* An absolute ``pathlib.Path``, which refers to a file anywhere in the filesystem. Unlike a string
  beginning with ``/``, it is *not* relative to the root of the documentation source.

All of the options of the ``image`` directive are supported, such as ``:alt:``, ``:width:`` and
``:target:``.


Basic Examples
--------------

An image stored alongside code
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Given this code in ``pictures.py``, which has an adjacent ``images`` directory,

.. literalinclude:: ../code/pictures.py
   :language: python3

the following ``image-ref`` directive

::

  .. image-ref:: pictures.palette_filepath
     :alt: Four coloured stripes

gives this image:

.. image-ref:: pictures.palette_filepath
   :alt: Four coloured stripes

An image located by a function
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The object can also be a callable with literal arguments, so this directive

::

  .. image-ref:: pictures.image_filepath("palette.svg")
     :alt: Four narrow coloured stripes
     :width: 120px

gives a smaller version of the same image:

.. image-ref:: pictures.image_filepath("palette.svg")
   :alt: Four narrow coloured stripes
   :width: 120px

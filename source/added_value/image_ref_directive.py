import os
from pathlib import Path, PurePath

from docutils.parsers.rst.directives.images import Image

from added_value.importer import import_object
from added_value.invoke import parse_call, resolve_attr


class ImageRefDirective(Image):
    """Embed an image, the location of which is given by a Python object.

    The object can be a string, which is interpreted in the same way as the argument to the
    standard image directive, or a path. Absolute paths refer to files anywhere in the filesystem,
    and so can be used to refer to images stored alongside Python code.
    """

    def run(self):
        name = self.arguments[0]
        try:
            attribute_name, args = parse_call(name)
        except ValueError as e:
            raise self.error(str(e))
        attr, prefixed_name = import_object(attribute_name, context=self)
        obj = resolve_attr(attr, args)

        self.arguments[0] = self.interpret_obj(obj)
        return super().run()

    def interpret_obj(self, obj):
        """Interpret the given Python object as an argument for the image directive.

        Args:
            obj: A string or path.

        Returns:
            A string which can be used as the argument to the image directive.
        """
        if isinstance(obj, str):
            return obj
        if isinstance(obj, PurePath):
            path = self.relative_to_document(obj) if obj.is_absolute() else obj
            # The image directive removes any whitespace which isn't escaped.
            return path.as_posix().replace("\\", "\\\\").replace(" ", "\\ ")
        raise self.error(
            "Cannot make an image from object {!r} ; expected a string or a path.".format(obj)
        )

    def relative_to_document(self, path):
        """Convert an absolute path to one relative to the directory containing the document.

        This is necessary because Sphinx interprets absolute image paths as being relative to the
        root of the documentation source, rather than the root of the filesystem.
        """
        env = self.state.document.settings.env
        document_dirpath = Path(env.doc2path(env.docname)).parent.resolve()
        try:
            return Path(os.path.relpath(path, start=document_dirpath))
        except ValueError as e:  # On Windows, the path may be on a different drive
            raise self.error("Cannot refer to image {} ; {}.".format(path, e))

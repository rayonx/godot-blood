#include "interface.h"
#include "class_slots.h"

#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>

enum {
	MAX_ARGS = 16,
	VARIANT_WORDS = 3,
	MESSAGE_SIZE = 256,
	NOTIFICATION_POSTINITIALIZE = 0,
	TYPE_OBJECT = GDEXTENSION_VARIANT_TYPE_OBJECT,
	TYPE_STRING_NAME = GDEXTENSION_VARIANT_TYPE_STRING_NAME,
	TYPE_VARIANT = GDEXTENSION_VARIANT_TYPE_VARIANT_MAX,
};

typedef uint64_t StringName;

static _Atomic GDExtensionMethodBindPtr methods[METHOD_SLOTS];
static _Atomic(void *) tags[CLASS_SLOTS];
static _Atomic GDExtensionObjectPtr singletons[CLASS_SLOTS];

void gb_destroy(uint32_t type, void *value);
void gb_variant_from_type(uint32_t type, void *variant, void *value);

static StringName string_name(const char *text, size_t length) {
	StringName name = 0;
	gb_string_name_new_with_utf8_chars_and_len(&name, text, (GDExtensionInt)length);
	return name;
}

static void report(const char *problem, const char *class_name, size_t class_length, const char *name, size_t length) {
	char message[MESSAGE_SIZE];
	snprintf(message, sizeof(message), "%.*s.%.*s", (int)class_length, class_name, (int)length, name);
	gb_print_error_with_message(message, problem, "Blood", "", 0, 0);
}

static void set_default(uint32_t type, uint64_t *value) {
	if (type == GDEXTENSION_VARIANT_TYPE_NIL || type == TYPE_OBJECT || type == TYPE_VARIANT) return;
	gb_variant_get_ptr_constructor(type, 0)(value, NULL);
}

static GDExtensionMethodBindPtr find(uint32_t slot, const char *class_name, size_t class_length, const char *name, size_t length, int64_t hash) {
	if (slot >= METHOD_SLOTS) abort();
	GDExtensionMethodBindPtr method = atomic_load_explicit(&methods[slot], memory_order_acquire);
	if (!method) {
		StringName class_key = string_name(class_name, class_length);
		StringName key = string_name(name, length);
		method = gb_classdb_get_method_bind(&class_key, &key, hash);
		gb_destroy(TYPE_STRING_NAME, &class_key);
		gb_destroy(TYPE_STRING_NAME, &key);
		if (method) atomic_store_explicit(&methods[slot], method, memory_order_release);
	}
	if (!method) report("Godot has no such method", class_name, class_length, name, length);
	return method;
}

static void ptrcall(GDExtensionMethodBindPtr method, uint64_t object, const uint64_t *args, const uint32_t *offsets, size_t count, uint32_t return_type, uint64_t *ret) {
	if (!method) {
		set_default(return_type, ret);
		return;
	}
	if (count > MAX_ARGS) abort();
	const void *pointers[MAX_ARGS];
	for (size_t i = 0; i < count; i++) pointers[i] = args + offsets[i];
	if (return_type == GDEXTENSION_VARIANT_TYPE_ARRAY || return_type == GDEXTENSION_VARIANT_TYPE_DICTIONARY) set_default(return_type, ret);
	gb_object_method_bind_ptrcall(method, (GDExtensionObjectPtr)object, pointers, ret);
}

void gb_class_call(uint32_t slot, const char *class_name, size_t class_length, const char *name, size_t length, int64_t hash, uint64_t object, const uint64_t *args, const uint32_t *offsets, size_t count, uint32_t return_type, uint64_t *ret) {
	if (!object) report("The object is null", class_name, class_length, name, length);
	GDExtensionMethodBindPtr method = object ? find(slot, class_name, class_length, name, length, hash) : NULL;
	ptrcall(method, object, args, offsets, count, return_type, ret);
}

void gb_class_call_static(uint32_t slot, const char *class_name, size_t class_length, const char *name, size_t length, int64_t hash, const uint64_t *args, const uint32_t *offsets, size_t count, uint32_t return_type, uint64_t *ret) {
	ptrcall(find(slot, class_name, class_length, name, length, hash), 0, args, offsets, count, return_type, ret);
}

void gb_class_call_variadic(uint32_t slot, const char *class_name, size_t class_length, const char *name, size_t length, int64_t hash, uint64_t object, const uint64_t *variants, size_t words, uint64_t *ret) {
	if (!object) report("The object is null", class_name, class_length, name, length);
	GDExtensionMethodBindPtr method = object ? find(slot, class_name, class_length, name, length, hash) : NULL;
	if (!method) return;
	size_t count = words / VARIANT_WORDS;
	const void **pointers = malloc((count + 1) * sizeof(void *));
	if (!pointers) abort();
	for (size_t i = 0; i < count; i++) pointers[i] = variants + i * VARIANT_WORDS;
	GDExtensionCallError error = { GDEXTENSION_CALL_OK, 0, 0 };
	gb_object_method_bind_call(method, (GDExtensionObjectPtr)object, (const GDExtensionConstVariantPtr *)pointers, (GDExtensionInt)count, ret, &error);
	free(pointers);
	if (error.error != GDEXTENSION_CALL_OK) report("Godot refused the arguments", class_name, class_length, name, length);
}

uint64_t gb_class_cast(uint32_t slot, const char *name, size_t length, uint64_t object) {
	if (slot >= CLASS_SLOTS) abort();
	if (!object) return 0;
	void *tag = atomic_load_explicit(&tags[slot], memory_order_acquire);
	if (!tag) {
		StringName key = string_name(name, length);
		tag = gb_classdb_get_class_tag(&key);
		gb_destroy(TYPE_STRING_NAME, &key);
		if (tag) atomic_store_explicit(&tags[slot], tag, memory_order_release);
	}
	return tag ? (uint64_t)gb_object_cast_to((GDExtensionConstObjectPtr)object, tag) : 0;
}

uint64_t gb_class_create(const char *name, size_t length) {
	StringName key = string_name(name, length);
	GDExtensionObjectPtr object = gb_classdb_construct_object3(&key);
	gb_destroy(TYPE_STRING_NAME, &key);
	if (!object) return 0;
	int64_t what = NOTIFICATION_POSTINITIALIZE;
	GDExtensionBool reversed = 0;
	const void *args[] = { &what, &reversed };
	GDExtensionMethodBindPtr notification = find(SLOT_NOTIFICATION, "Object", 6, "notification", 12, HASH_NOTIFICATION);
	gb_object_method_bind_ptrcall(notification, object, args, NULL);
	return (uint64_t)object;
}

uint64_t gb_class_singleton(uint32_t slot, const char *name, size_t length) {
	if (slot >= CLASS_SLOTS) abort();
	GDExtensionObjectPtr singleton = atomic_load_explicit(&singletons[slot], memory_order_acquire);
	if (!singleton) {
		StringName key = string_name(name, length);
		singleton = gb_global_get_singleton(&key);
		gb_destroy(TYPE_STRING_NAME, &key);
		if (singleton) atomic_store_explicit(&singletons[slot], singleton, memory_order_release);
	}
	return (uint64_t)singleton;
}

void gb_object_free(uint64_t object) {
	if (!object) return;
	if (gb_class_cast(SLOT_REF_COUNTED, "RefCounted", 10, object)) {
		gb_print_error_with_message("Object.free", "A reference-counted object is released, not freed", "Blood", "", 0, 0);
		return;
	}
	gb_object_destroy((GDExtensionObjectPtr)object);
}

void gb_object_retain(uint64_t object) {
	if (!object) return;
	GDExtensionBool is_alive = 0;
	gb_object_method_bind_ptrcall(find(SLOT_INIT_REF, "RefCounted", 10, "init_ref", 8, HASH_INIT_REF), (GDExtensionObjectPtr)object, NULL, &is_alive);
}

void gb_object_release(uint64_t object) {
	if (!object) return;
	GDExtensionBool is_last = 0;
	gb_object_method_bind_ptrcall(find(SLOT_UNREFERENCE, "RefCounted", 10, "unreference", 11, HASH_UNREFERENCE), (GDExtensionObjectPtr)object, NULL, &is_last);
	if (is_last) gb_object_destroy((GDExtensionObjectPtr)object);
}

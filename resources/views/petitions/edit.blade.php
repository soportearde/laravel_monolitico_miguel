@extends('layouts.public')

@section('title', 'Editar Petición')

@section('content')

    <div class="container py-4">
        <div class="row justify-content-center">
            <div class="col-md-8">

                <h1 class="mb-4 text-center">Editar petición</h1>

                @if ($errors->any())
                    <div class="alert alert-danger">
                        <ul class="mb-0">
                            @foreach ($errors->all() as $error)
                                <li>{{ $error }}</li>
                            @endforeach
                        </ul>
                    </div>
                @endif

                <form action="{{ route('petitions.update', $petition->id) }}"
                      method="POST" enctype="multipart/form-data">

                    @csrf
                    @method('PUT')

                    <div class="mb-3">
                        <label class="form-label">Título</label>
                        <input type="text" name="title"
                               class="form-control"
                               value="{{ old('title', $petition->title) }}"
                               required>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Descripción</label>
                        <textarea name="description"
                                  class="form-control"
                                  rows="6"
                                  required>{{ old('description', $petition->description) }}</textarea>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Destinatario</label>
                        <input type="text"
                               name="destinatary"
                               class="form-control"
                               value="{{ old('destinatary', $petition->destinatary) }}"
                               required>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Categoría</label>
                        <select name="category" class="form-select" required>
                            @foreach($categories as $cat)
                                <option value="{{ $cat->id }}"
                                    {{ $petition->category_id == $cat->id ? 'selected' : '' }}>
                                    {{ $cat->name }}
                                </option>
                            @endforeach
                        </select>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Imagen (opcional)</label>
                        <input type="file" name="file" class="form-control" accept="image/*">

                        @if ($petition->files->count() > 0)
                            <div class="mt-2">
                                <p>Imagen actual:</p>
                                <img src="{{ asset('assets/images/petitions/' . $petition->files->first()->file_path) }}"
                                     alt="Imagen petición"
                                     width="180"
                                     class="rounded shadow">
                            </div>
                        @endif
                    </div>

                    <div class="d-flex justify-content-end mt-3">
                        <a href="{{ route('petitions.mine') }}"
                           class="btn btn-secondary me-2">Cancelar</a>

                        <button type="submit" class="btn btn-danger">
                            Guardar cambios
                        </button>
                    </div>

                </form>

            </div>
        </div>
    </div>

@endsection

@extends('layouts.public')

@section('title', 'Crear petición')

@section('content')
    <div class="container py-4">
        <div class="row justify-content-center">
            <div class="col-md-8">

                <h1 class="mb-4 text-center">Crear una petición</h1>

                @if ($errors->any())
                    <div class="alert alert-danger">
                        <ul class="mb-0">
                            @foreach ($errors->all() as $error)
                                <li>{{ $error }}</li>
                            @endforeach
                        </ul>
                    </div>
                @endif

                <form action="{{ url('/petitions') }}" method="POST" enctype="multipart/form-data">
                    @csrf

                    <div class="mb-3">
                        <label class="form-label">Título de la petición</label>
                        <input type="text" name="title" class="form-control"
                               value="{{ old('title') }}" required>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Descripción</label>
                        <textarea name="description" class="form-control" rows="6" required>{{ old('description') }}</textarea>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Destinatario</label>
                        <input type="text" name="destinatary" class="form-control"
                               value="{{ old('destinatary') }}" required
                               placeholder="Ej: Ayuntamiento de Logroño">
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Categoría</label>
                        <select name="category" class="form-select" required>
                            <option value="" disabled selected>Selecciona una categoría</option>
                            @foreach($categories as $cat)
                                <option value="{{ $cat->id }}"
                                    {{ old('category') == $cat->id ? 'selected' : '' }}>
                                    {{ $cat->name }}
                                </option>
                            @endforeach
                        </select>
                    </div>

                    <div class="mb-3">
                        <label class="form-label">Imagen (obligatoria)</label>
                        <input type="file" name="file" class="form-control"
                               accept="image/*" required>
                    </div>

                    <div class="d-flex justify-content-end">
                        <a href="/mypetitions" class="btn btn-secondary me-2">Cancelar</a>
                        <button type="submit" class="btn btn-danger">Publicar petición</button>
                    </div>
                </form>

            </div>
        </div>
    </div>
@endsection

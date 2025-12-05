@extends('layouts.public')

@section('title', 'Mis firmas')

@section('content')

    <div class="container my-5">

        <h1 class="mb-4 text-center fw-bold">Mis firmas</h1>

        @if ($signedPetitions->isEmpty())
            <div class="alert alert-info text-center py-4">
                Todavía no has firmado ninguna petición.
                <br><br>
                <a href="{{ route('petitions.index') }}" class="btn btn-danger">
                    Ver peticiones disponibles
                </a>
            </div>
        @endif

        @if(!$signedPetitions->isEmpty())
            <div class="row g-4">

                @foreach ($signedPetitions as $petition)
                    <div class="col-md-4">
                        <div class="card h-100 shadow-sm p-2">

                            <img src="{{ asset('assets/images/petitions/' . $petition->files->first()->file_path) }}"
                                 class="card-img-top rounded mb-2"
                                 style="height: 200px; object-fit: cover;">

                            <div class="card-body">

                                <h5 class="fw-bold">{{ $petition->title }}</h5>

                                <p class="text-muted">
                                    {{ Str::limit($petition->description, 100) }}
                                </p>

                                <p class="small text-secondary">
                                    Firmada el:
                                    {{ optional($petition->pivot->created_at)->format('d/m/Y') ?? 'Fecha no disponible' }}

                                </p>

                                <a href="{{ route('petitions.show', $petition->id) }}"
                                   class="btn btn-outline-dark w-100">
                                    Ver petición
                                </a>

                            </div>
                        </div>
                    </div>
                @endforeach

            </div>
        @endif

    </div>

@endsection
